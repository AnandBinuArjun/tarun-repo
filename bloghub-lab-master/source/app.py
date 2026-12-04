from flask import Flask, request, render_template, redirect, url_for, send_file, jsonify, make_response, session, flash
from jinja2 import Template
import sqlite3
import os
import sys
from lxml import etree
import requests
from datetime import datetime
import markdown
from pygments import highlight
from pygments.lexers import get_lexer_by_name
from pygments.formatters import HtmlFormatter
import base64
import re
import threading
import time
import hashlib
from functools import wraps

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bloghub_secret_key_prod_2024'
DB_PATH = '/app/data/bloghub.db'

# Cleanup thread function
def cleanup_thread():
    """Background thread that cleans database every 10 minutes"""
    while True:
        time.sleep(600)  # 10 minutes
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Get seed boundaries from seed_state table
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_post_id',))
            result = cursor.fetchone()
            max_post_id = result[0] if result else 999
            
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_comment_id',))
            result = cursor.fetchone()
            max_comment_id = result[0] if result else 250
            
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_user_id',))
            result = cursor.fetchone()
            max_user_id = result[0] if result else 250
            
            # Count items to be deleted
            cursor.execute(f'SELECT COUNT(*) FROM posts WHERE id > {max_post_id}')
            posts_count = cursor.fetchone()[0]
            
            cursor.execute(f'SELECT COUNT(*) FROM comments WHERE id > {max_comment_id}')
            comments_count = cursor.fetchone()[0]
            
            cursor.execute(f'SELECT COUNT(*) FROM users WHERE id > {max_user_id}')
            users_count = cursor.fetchone()[0]
            
            # Delete posts created after seeding
            cursor.execute(f'DELETE FROM posts WHERE id > {max_post_id}')
            
            # Delete new comments
            cursor.execute(f'DELETE FROM comments WHERE id > {max_comment_id}')
            
            # Delete new users
            cursor.execute(f'DELETE FROM users WHERE id > {max_user_id}')
            
            # Clean orphaned data
            cursor.execute('DELETE FROM post_tags WHERE post_id NOT IN (SELECT id FROM posts)')
            cursor.execute('DELETE FROM comments WHERE post_id NOT IN (SELECT id FROM posts)')
            cursor.execute('DELETE FROM user_preferences WHERE user_id NOT IN (SELECT id FROM users)')
            
            conn.commit()
            conn.close()
            
            if posts_count > 0 or comments_count > 0 or users_count > 0:
                print(f"[CLEANUP {datetime.now().strftime('%H:%M:%S')}] Removed: {posts_count} posts, {comments_count} comments, {users_count} users")
            else:
                print(f"[CLEANUP {datetime.now().strftime('%H:%M:%S')}] No new data to clean")
        except Exception as e:
            print(f"[CLEANUP ERROR] {e}")


def get_db_connection():
    """Get database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ============================================================================
# AUTHENTICATION HELPERS
# ============================================================================

def admin_required(f):
    """Decorator to require admin authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login', next=request.url))
        if not session.get('is_admin'):
            return "Forbidden - Admin access required", 403
        return f(*args, **kwargs)
    return decorated_function


def login_required(f):
    """Decorator to require user authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        
        if username and password:
            # Hash password with SHA256 (intentionally weak for vulnerable app)
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                          (username, password_hash))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                # Set session data (vulnerable to session forgery!)
                session['logged_in'] = True
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['is_admin'] = bool(user['is_admin'])
                
                next_page = request.args.get('next', '/')
                return redirect(next_page)
            else:
                flash('Invalid username or password', 'error')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    return redirect(url_for('home'))


# ============================================================================
# CORE ROUTES
# ============================================================================

@app.route('/')
def home():
    """Home page with featured and recent posts"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Featured posts
    cursor.execute('''
        SELECT p.*, u.username, u.avatar_url, c.name as category_name,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) as like_count,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count
        FROM posts p
        JOIN users u ON p.author_id = u.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.is_featured = 1 AND p.is_draft = 0
        ORDER BY p.published_at DESC
        LIMIT 3
    ''')
    featured_posts = cursor.fetchall()
    
    # Recent posts
    cursor.execute('''
        SELECT p.*, u.username, u.avatar_url, c.name as category_name,
               (SELECT COUNT(*) FROM comments WHERE post_id = p.id) as comment_count
        FROM posts p
        JOIN users u ON p.author_id = u.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.is_draft = 0
        ORDER BY p.published_at DESC
        LIMIT 12
    ''')
    recent_posts = cursor.fetchall()
    
    # Popular tags
    cursor.execute('SELECT * FROM tags ORDER BY usage_count DESC LIMIT 20')
    popular_tags = cursor.fetchall()
    
    # Categories
    cursor.execute('SELECT * FROM categories ORDER BY post_count DESC')
    categories = cursor.fetchall()
    
    conn.close()
    return render_template('home.html', featured_posts=featured_posts, 
                         recent_posts=recent_posts, popular_tags=popular_tags,
                         categories=categories, 
                         logged_in=session.get('logged_in', False),
                         is_admin=session.get('is_admin', False),
                         username=session.get('username', ''))

# ============================================================================
# SEARCH FUNCTIONALITY
# ============================================================================

@app.route('/search')
def search():
    """Advanced search with multiple filters"""
    search_term = request.args.get('q', '')
    author_filter = request.args.get('author', '')
    tag_filter = request.args.get('tag', '')
    sort_field = request.args.get('sort', 'published_at')
    category_filter = request.args.get('category', '')
    
    results = []
    error = None
    
    if search_term or author_filter or tag_filter or category_filter:
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Simplified query for easier SQLi exploitation (6 columns only!)
            query = f"""
                SELECT p.id, p.title, p.excerpt, p.slug, p.author_id, u.username
                FROM posts p
                JOIN users u ON p.author_id = u.id
                WHERE p.is_draft = 0
            """
            
            if search_term:
                query += f" AND (p.title = '{search_term}' OR p.content LIKE '%{search_term}%')"
            
            if author_filter:
                query += f" AND u.username = '{author_filter}'"
            
            if tag_filter:
                query += f" AND p.id IN (SELECT pt.post_id FROM post_tags pt JOIN tags t ON pt.tag_id = t.id WHERE t.name = '{tag_filter}')"
            
            if category_filter:
                query += f" AND p.category_id = (SELECT id FROM categories WHERE slug = '{category_filter}')"
            
            query += f" ORDER BY p.{sort_field} DESC"
            query += " LIMIT 50"
            
            cursor.execute(query)
            results = cursor.fetchall()
            conn.close()
        except Exception as e:
            error = str(e)
    
    # Get filters for UI
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT DISTINCT username FROM users ORDER BY username')
    authors = cursor.fetchall()
    cursor.execute('SELECT * FROM tags ORDER BY name LIMIT 50')
    tags = cursor.fetchall()
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('search.html', search_term=search_term, results=results, 
                         error=error, authors=authors, tags=tags, categories=categories,
                         author_filter=author_filter, tag_filter=tag_filter, 
                         category_filter=category_filter)

@app.route('/post/<post_id>')
def view_post(post_id):
    """View individual blog post with comments"""
    preview_token = request.args.get('preview')
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Simplified query for easier SQLi exploitation (8 columns only!)
        query = f"""
            SELECT p.id, p.title, p.content, p.author_id, p.is_draft, 
                   p.view_count, p.reading_time, u.username
            FROM posts p
            JOIN users u ON p.author_id = u.id
            WHERE p.id = {post_id}
        """
        
        cursor.execute(query)
        post = cursor.fetchone()
        
        if not post:
            conn.close()
            return "Post not found", 404
        
        # Check draft access
        if post['is_draft']:
            expected_token = base64.b64encode(f"{post['author_id']}:{post_id}".encode()).decode()
            if preview_token != expected_token:
                conn.close()
                return "Unauthorized - This is a draft post", 403
        
        # Get comments
        cursor.execute('''
            SELECT c.*, 
                   (SELECT COUNT(*) FROM comments WHERE parent_id = c.id) as reply_count
            FROM comments c
            WHERE c.post_id = ? AND c.parent_id IS NULL
            ORDER BY c.created_at DESC
        ''', (post['id'],))
        comments = cursor.fetchall()
        
        # Get comment replies
        for comment in comments:
            cursor.execute('''
                SELECT * FROM comments
                WHERE parent_id = ?
                ORDER BY created_at ASC
            ''', (comment['id'],))
            comment_dict = dict(comment)
            comment_dict['replies'] = cursor.fetchall()
        
        # Convert markdown to HTML
        post_dict = dict(post)
        post_dict['content_html'] = markdown.markdown(post['content'], extensions=['fenced_code', 'codehilite'])
        
        conn.close()
        
        return render_template('post.html', post=post_dict, comments=comments)
    except Exception as e:
        conn.close()
        return f"Error: {str(e)}", 500

# ============================================================================
# USER API ENDPOINTS
# ============================================================================

@app.route('/api/user/<int:user_id>/preferences')
def get_user_preferences(user_id):
    """Get user preferences via API"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Return user preferences
    cursor.execute('''
        SELECT u.username, u.email, up.private_email, up.api_key, 
               up.secret_note, up.webhook_url, up.email_notifications
        FROM user_preferences up
        JOIN users u ON up.user_id = u.id
        WHERE up.user_id = ?
    ''', (user_id,))
    
    prefs = cursor.fetchone()
    
    if not prefs:
        conn.close()
        return jsonify({'error': 'User not found'}), 404
    
    result = dict(prefs)
    
    conn.close()
    return jsonify(result)

# ============================================================================
# COMMENT FUNCTIONALITY
# ============================================================================

@app.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    """Add comment to blog post"""
    author_name = request.form.get('author_name', 'Anonymous')
    author_email = request.form.get('author_email', '')
    content = request.form.get('content', '')
    parent_id = request.form.get('parent_id')
    
    if content:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Store comment in database
        cursor.execute('''
            INSERT INTO comments (post_id, parent_id, author_name, author_email, content)
            VALUES (?, ?, ?, ?, ?)
        ''', (post_id, parent_id if parent_id else None, author_name, author_email, content))
        
        conn.commit()
        conn.close()
    
    return redirect(url_for('view_post', post_id=post_id))

# ============================================================================
# PREVIEW FUNCTIONALITY
# ============================================================================

@app.route('/preview', methods=['GET', 'POST'])
def preview():
    """Markdown preview tool"""
    preview_html = ''
    raw_content = ''
    
    if request.method == 'POST':
        raw_content = request.form.get('content', '')
        render_mode = request.form.get('render_mode', 'markdown')
        
        try:
            if render_mode == 'template':
                # Advanced rendering mode
                template = Template(raw_content)
                preview_html = template.render(config=app.config, env=os.environ)
            else:
                preview_html = markdown.markdown(raw_content, extensions=['fenced_code', 'codehilite'])
        except Exception as e:
            preview_html = f"Error rendering preview: {str(e)}"
    
    return render_template('preview.html', preview_html=preview_html, raw_content=raw_content)

@app.errorhandler(404)
def handle_404(e):
    """Custom 404 error handler"""
    custom_message = request.args.get('message', 'Page not found')
    
    try:
        template = Template(f"<h1>404 Error</h1><p>{custom_message}</p>")
        error_html = template.render(config=app.config, env=os.environ)
        return error_html, 404
    except:
        return "Page not found", 404

# ============================================================================
# STATIC FILE SERVING
# ============================================================================

@app.route('/static/')
@app.route('/static/<path:filename>')
def serve_static(filename=None):
    """Serve static files - vulnerable to path traversal"""
    try:
        # Check for file parameter (alternative method)
        if not filename:
            filename = request.args.get('file', '')
        
        if not filename:
            return "No file specified", 400
        
        # Basic path check (ineffective - just detects but allows)
        if '../' in filename or '..\\' in filename:
            pass  # Detection only, no blocking
        
        # Vulnerable: Use string concatenation instead of os.path.join
        # This prevents Python's path normalization
        file_path = '/app/static/' + filename
        
        # Read file directly (vulnerable to path traversal)
        with open(file_path, 'rb') as f:
            content = f.read()
            # Default to binary stream to make exploitation reliable for any file type
            return content, 200, {'Content-Type': 'application/octet-stream'}
    except Exception as e:
        return f"Error: {str(e)}", 404

@app.route('/admin/logs')
def view_logs():
    """View application logs"""
    log_file = request.args.get('file', 'app.log')
    
    try:
        # Simple blacklist check
        blocked = ['../../../', '..\\..\\..\\']
        if any(b in log_file for b in blocked):
            return "Access denied", 403
        
        file_path = f'/app/logs/{log_file}'
        
        with open(file_path, 'rb') as f:
            content = f.read()
        
        # Return as plain text/binary for reliability when reading arbitrary files
        return content, 200, {'Content-Type': 'application/octet-stream'}
    except Exception as e:
        return f"Error reading log: {str(e)}", 500

# ============================================================================
# IMPORT/EXPORT FUNCTIONALITY
# ============================================================================

@app.route('/import', methods=['GET', 'POST'])
def import_posts():
    """Import posts from XML"""
    result = ''
    
    if request.method == 'POST':
        xml_content = request.form.get('xml_content', '')
        
        if xml_content:
            try:
                # Parse XML with entity resolution
                parser = etree.XMLParser(resolve_entities=True, no_network=False)
                root = etree.fromstring(xml_content.encode(), parser)
                
                # Get first user ID for author
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute('SELECT id FROM users ORDER BY id LIMIT 1')
                author_id = cursor.fetchone()['id']
                
                posts_imported = 0
                for post_elem in root.findall('.//post'):
                    title = post_elem.find('title').text if post_elem.find('title') is not None else 'Untitled'
                    content = post_elem.find('content').text if post_elem.find('content') is not None else ''
                    
                    slug = title.lower().replace(' ', '-')[:100]
                    excerpt = content[:200] + '...' if len(content) > 200 else content
                    reading_time = len(content.split()) // 200 + 1
                    
                    cursor.execute('''
                        INSERT INTO posts (title, slug, content, excerpt, author_id, category_id, 
                                         reading_time, is_draft, published_at, created_at)
                        VALUES (?, ?, ?, ?, ?, 1, ?, 0, ?, ?)
                    ''', (title, slug, content, excerpt, author_id, reading_time, datetime.now(), datetime.now()))
                    posts_imported += 1
                
                conn.commit()
                conn.close()
                
                result = f"<p class='alert alert-success'>Successfully imported {posts_imported} posts!</p><h6>Parsed XML:</h6><pre style='background: #1e293b; color: #e2e8f0; padding: 1rem; border-radius: 8px; overflow-x: auto;'>{etree.tostring(root, encoding='unicode', pretty_print=True)}</pre>"
            except Exception as e:
                result = f"<p class='alert alert-danger'>Error importing posts: {str(e)}</p>"
    
    return render_template('import.html', result=result)

# ============================================================================
# POST CREATION
# ============================================================================

@app.route('/create', methods=['GET', 'POST'])
def create_post():
    """Create new blog post"""
    if request.method == 'POST':
        title = request.form.get('title', '')
        content = request.form.get('content', '')
        featured_image = request.form.get('featured_image', '')
        category_id = request.form.get('category_id', 1)
        callback_url = request.form.get('callback_url', '')
        
        # Send notification webhook
        if callback_url:
            try:
                webhook_data = {'event': 'post.created', 'title': title}
                response = requests.post(callback_url, json=webhook_data, timeout=5)
            except:
                pass
        
        # Fetch featured image
        image_data = None
        if featured_image:
            try:
                response = requests.get(featured_image, timeout=5)
                image_data = response.text[:200]  # Store first 200 chars
            except:
                pass
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get first user ID as default author
        cursor.execute('SELECT id FROM users ORDER BY id LIMIT 1')
        author_id = cursor.fetchone()['id']
        
        slug = title.lower().replace(' ', '-')[:100]
        excerpt = content[:200] + '...' if len(content) > 200 else content
        reading_time = len(content.split()) // 200 + 1
        
        cursor.execute('''
            INSERT INTO posts (title, slug, content, excerpt, author_id, category_id, 
                             featured_image, reading_time, published_at, created_at, is_draft)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
        ''', (title, slug, content, excerpt, author_id, category_id, featured_image, 
              reading_time, datetime.now(), datetime.now()))
        
        post_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return redirect(url_for('view_post', post_id=post_id))
    
    # Get categories for form
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM categories')
    categories = cursor.fetchall()
    conn.close()
    
    return render_template('create.html', categories=categories)

# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@app.route('/admin/debug')
def debug_info():
    """Debug information page - exposes sensitive configuration data"""
    # Development debug information
    # Convert app.config to serializable dict
    config_dict = {}
    for key, value in app.config.items():
        try:
            import json
            json.dumps(value)  # Test if serializable
            config_dict[key] = value
        except:
            config_dict[key] = str(value)  # Convert non-serializable to string
    
    # Expose debug information
    debug_data = {
        'app_config': config_dict,
        'working_directory': os.getcwd(),
        'python_version': sys.version,
        'flask_version': '2.0.3',
        'secret_key': app.config.get('SECRET_KEY', ''),
    }
    
    return jsonify(debug_data)


@app.route('/admin')
@admin_required
def admin_panel():
    """Admin panel - requires admin session"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) as count FROM users')
    user_count = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) as count FROM posts')
    post_count = cursor.fetchone()['count']
    
    cursor.execute('SELECT COUNT(*) as count FROM comments')
    comment_count = cursor.fetchone()['count']
    
    # Get recent users
    cursor.execute('SELECT * FROM users ORDER BY created_at DESC LIMIT 10')
    recent_users = cursor.fetchall()
    
    # Get secret admin data
    cursor.execute('SELECT * FROM user_preferences WHERE user_id = ?', (session.get('user_id'),))
    admin_prefs = cursor.fetchone()
    
    conn.close()
    
    return render_template('admin.html', 
                         user_count=user_count,
                         post_count=post_count,
                         comment_count=comment_count,
                         recent_users=recent_users,
                         admin_prefs=admin_prefs)


@app.route('/admin/users')
@admin_required
def admin_users():
    """Admin user management - requires admin session"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT u.*, up.api_key, up.secret_note 
        FROM users u 
        LEFT JOIN user_preferences up ON u.id = up.user_id 
        ORDER BY u.created_at DESC
    ''')
    users = cursor.fetchall()
    conn.close()
    
    return render_template('admin_users.html', users=users)

@app.route('/.git/')
@app.route('/.git/<path:filename>')
def serve_git(filename=''):
    """Serve git directory with listing support"""
    try:
        if filename:
            file_path = os.path.join('/app/.git', filename)
        else:
            file_path = '/app/.git'
        
        # If it's a directory, show listing
        if os.path.isdir(file_path):
            files = os.listdir(file_path)
            listing = f"<h1>Index of /.git/{filename}</h1><hr><ul>"
            if filename:
                listing += '<li><a href="../">../</a></li>'
            for f in files:
                full_path = os.path.join(file_path, f)
                if os.path.isdir(full_path):
                    listing += f'<li><a href="{f}/">{f}/</a></li>'
                else:
                    listing += f'<li><a href="{f}">{f}</a></li>'
            listing += "</ul><hr>"
            return listing, 200
        else:
            # Serve file
            return send_file(file_path)
    except Exception as e:
        return f"Error: {str(e)}", 404

# ============================================================================
# REDIRECT FUNCTIONALITY
# ============================================================================

@app.route('/redirect')
def external_redirect():
    """External link redirect"""
    url = request.args.get('url', '/')
    ref = request.args.get('ref', 'direct')
    
    # Log redirect for tracking
    with open('/app/logs/redirects.log', 'a') as f:
        f.write(f"{datetime.now()} - Redirect to: {url} (ref: {ref})\\n")
    
    return redirect(url)

@app.route('/oauth/callback')
def oauth_callback():
    """OAuth callback handler"""
    redirect_uri = request.args.get('redirect_uri', '/')
    code = request.args.get('code', '')
    
    # Handle OAuth callback
    if code:
        return redirect(redirect_uri)
    
    return "Invalid OAuth request", 400

# ============================================================================
# SSRF ENDPOINTS
# ============================================================================

@app.route('/api/webhook', methods=['POST'])
def webhook():
    """Webhook endpoint for SSRF testing"""
    try:
        callback_url = request.json.get('url', '')
        
        if callback_url:
            import requests
            # Make request to user-controlled URL (SSRF vulnerability)
            response = requests.get(callback_url, timeout=5)
            
            # Return success response
            return jsonify({
                'status': 'success',
                'message': 'Webhook processed successfully',
                'callback_status': response.status_code,
                'callback_response_length': len(response.content)
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
    
    return jsonify({'status': 'error', 'message': 'No URL provided'}), 400

@app.route('/api/image-proxy')
def image_proxy():
    """Image proxy endpoint for SSRF testing"""
    image_url = request.args.get('url', '')
    
    if image_url:
        try:
            import requests
            response = requests.get(image_url, timeout=5)
            
            # Return image
            resp = make_response(response.content)
            resp.headers['Content-Type'] = response.headers.get('Content-Type', 'image/jpeg')
            return resp
        except Exception as e:
            return f"Error fetching image: {str(e)}", 404
    
    return "No image URL provided", 400

# ============================================================================
# USER PROFILE
# ============================================================================

@app.route('/profile/<int:user_id>')
def profile(user_id):
    """User profile page"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return "User not found", 404
    
    cursor.execute('''
        SELECT p.*, c.name as category_name
        FROM posts p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.author_id = ? AND p.is_draft = 0
        ORDER BY p.published_at DESC
        LIMIT 20
    ''', (user_id,))
    posts = cursor.fetchall()
    
    conn.close()
    
    return render_template('profile.html', user=user, posts=posts)


@app.route('/user/<int:user_id>/drafts')
def user_drafts(user_id):
    """
    View user's draft posts - VULNERABLE TO IDOR
    
    This endpoint shows a user's draft posts with preview links.
    The preview token format is: base64(author_id:post_id)
    
    VULNERABILITY: No authentication check - any user can view any user's drafts
    by simply changing the user_id parameter. The preview tokens are predictable
    (just base64 encoded author_id:post_id), allowing access to confidential drafts.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get user info
    cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return "User not found", 404
    
    # VULNERABLE: No authentication - shows drafts for any user_id
    cursor.execute('''
        SELECT p.*, c.name as category_name
        FROM posts p
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.author_id = ? AND p.is_draft = 1
        ORDER BY p.created_at DESC
    ''', (user_id,))
    drafts = cursor.fetchall()
    
    # Generate preview tokens for each draft 
    drafts_with_tokens = []
    for draft in drafts:
        draft_dict = dict(draft)
        # Token format: base64(author_id:post_id) - PREDICTABLE!
        preview_token = base64.b64encode(f"{user_id}:{draft['id']}".encode()).decode()
        draft_dict['preview_token'] = preview_token
        draft_dict['preview_url'] = f"/post/{draft['id']}?preview={preview_token}"
        drafts_with_tokens.append(draft_dict)
    
    conn.close()
    
    return render_template('drafts.html', user=user, drafts=drafts_with_tokens)

# ============================================================================
# RSS FEED
# ============================================================================

@app.route('/rss.xml')
def rss_feed():
    """RSS feed - vulnerable to XXE when parsing user-supplied RSS URLs"""
    # Check if user wants to parse external RSS
    rss_url = request.args.get('url')
    
    if rss_url:
        try:
            # Fetch and parse external RSS (SSRF + potential XXE)
            import requests
            response = requests.get(rss_url, timeout=5)
            
            # Try to parse it as XML (XXE vulnerability)
            from lxml import etree
            parser = etree.XMLParser(resolve_entities=True, no_network=False)
            root = etree.fromstring(response.content, parser)
            parsed_xml = etree.tostring(
                root, encoding="unicode", pretty_print=True
            )
            return parsed_xml, 200, {"Content-Type": "application/xml; charset=utf-8"}
        except Exception as e:
            return f"Error parsing RSS: {str(e)}", 500
    
    # Generate our own RSS feed
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.*, u.username 
        FROM posts p
        JOIN users u ON p.author_id = u.id
        WHERE p.is_draft = 0
        ORDER BY p.published_at DESC
        LIMIT 20
    ''')
    posts = cursor.fetchall()
    conn.close()
    
    # Build RSS XML
    rss = '<?xml version="1.0" encoding="UTF-8"?>\n'
    rss += '<rss version="2.0">\n'
    rss += '  <channel>\n'
    rss += '    <title>BlogHub - Latest Posts</title>\n'
    rss += '    <link>http://localhost:5000</link>\n'
    rss += '    <description>Recent blog posts from BlogHub</description>\n'
    
    for post in posts:
        rss += '    <item>\n'
        rss += f'      <title>{post["title"]}</title>\n'
        rss += f'      <link>http://localhost:5000/post/{post["id"]}</link>\n'
        rss += f'      <description>{post["excerpt"]}</description>\n'
        rss += f'      <author>{post["username"]}</author>\n'
        rss += f'      <pubDate>{post["published_at"]}</pubDate>\n'
        rss += '    </item>\n'
    
    rss += '  </channel>\n'
    rss += '</rss>'
    
    return rss, 200, {'Content-Type': 'application/xml'}

# ============================================================================
# LIKE/BOOKMARK ENDPOINTS
# ============================================================================

@app.route('/post/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    """Like a post"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get user identifier (IP or session)
    user_identifier = request.remote_addr
    
    # Check if already liked
    cursor.execute('SELECT * FROM likes WHERE post_id = ? AND user_identifier = ?', 
                  (post_id, user_identifier))
    existing = cursor.fetchone()
    
    if existing:
        # Unlike
        cursor.execute('DELETE FROM likes WHERE post_id = ? AND user_identifier = ?',
                      (post_id, user_identifier))
        action = 'unliked'
    else:
        # Like
        cursor.execute('INSERT INTO likes (post_id, user_identifier) VALUES (?, ?)',
                      (post_id, user_identifier))
        action = 'liked'
    
    conn.commit()
    
    # Get new count
    cursor.execute('SELECT COUNT(*) as count FROM likes WHERE post_id = ?', (post_id,))
    count = cursor.fetchone()['count']
    
    conn.close()
    
    return jsonify({'action': action, 'count': count})

# ============================================================================
# ROBOTS.TXT AND SITEMAP
# ============================================================================

@app.route('/robots.txt')
def robots():
    """Robots.txt file"""
    robots_content = """User-agent: *
Allow: /
Disallow: /admin/
Disallow: /.git/
Disallow: /static/../

Sitemap: http://localhost:5000/sitemap.xml
"""
    return robots_content, 200, {'Content-Type': 'text/plain'}

@app.route('/sitemap.xml')
def sitemap():
    """Generate XML sitemap"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, slug, published_at FROM posts WHERE is_draft = 0 ORDER BY published_at DESC')
    posts = cursor.fetchall()
    conn.close()
    
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n'
    sitemap += '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    
    # Homepage
    sitemap += '  <url>\n'
    sitemap += '    <loc>http://localhost:5000/</loc>\n'
    sitemap += '    <priority>1.0</priority>\n'
    sitemap += '  </url>\n'
    
    # Posts
    for post in posts:
        sitemap += '  <url>\n'
        sitemap += f'    <loc>http://localhost:5000/post/{post["id"]}</loc>\n'
        sitemap += f'    <lastmod>{post["published_at"]}</lastmod>\n'
        sitemap += '    <priority>0.8</priority>\n'
        sitemap += '  </url>\n'
    
    sitemap += '</urlset>'
    
    return sitemap, 200, {'Content-Type': 'application/xml'}

# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/health')
def health():
    """Health check"""
    return jsonify({'status': 'healthy', 'service': 'BlogHub'})

@app.route('/c5f2e8a3-9b6d-4c1a-8e7f-2d4b9a6c3e8f', methods=['GET', 'POST'])
def reset_lab():
    """User-facing database reset endpoint (UUID-based for obscurity)"""
    # Check if reset action is requested (via POST or GET with action=reset)
    perform_reset = request.method == 'POST' or request.args.get('action') == 'reset'
    
    if perform_reset:
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Get seed boundaries from seed_state table
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_post_id',))
            result = cursor.fetchone()
            max_post_id = result[0] if result else 999
            
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_comment_id',))
            result = cursor.fetchone()
            max_comment_id = result[0] if result else 250
            
            cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_user_id',))
            result = cursor.fetchone()
            max_user_id = result[0] if result else 250
            
            # Count items to be deleted
            cursor.execute(f'SELECT COUNT(*) FROM posts WHERE id > {max_post_id}')
            posts_count = cursor.fetchone()[0]
            
            cursor.execute(f'SELECT COUNT(*) FROM comments WHERE id > {max_comment_id}')
            comments_count = cursor.fetchone()[0]
            
            cursor.execute(f'SELECT COUNT(*) FROM users WHERE id > {max_user_id}')
            users_count = cursor.fetchone()[0]
            
            # Delete posts created after seeding
            cursor.execute(f'DELETE FROM posts WHERE id > {max_post_id}')
            cursor.execute(f'DELETE FROM comments WHERE id > {max_comment_id}')
            cursor.execute(f'DELETE FROM users WHERE id > {max_user_id}')
            cursor.execute('DELETE FROM post_tags WHERE post_id NOT IN (SELECT id FROM posts)')
            cursor.execute('DELETE FROM comments WHERE post_id NOT IN (SELECT id FROM posts)')
            cursor.execute('DELETE FROM user_preferences WHERE user_id NOT IN (SELECT id FROM users)')
            
            conn.commit()
            conn.close()
            
            return jsonify({
                'status': 'success',
                'message': 'Database reset to initial state',
                'deleted': {
                    'posts': posts_count,
                    'comments': comments_count,
                    'users': users_count
                }
            })
        except Exception as e:
            return jsonify({'status': 'error', 'message': str(e)}), 500
    
    # GET request without action - show current stats
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get seed boundaries
        cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_post_id',))
        result = cursor.fetchone()
        max_post_id = result[0] if result else 999
        
        cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_comment_id',))
        result = cursor.fetchone()
        max_comment_id = result[0] if result else 250
        
        cursor.execute('SELECT value FROM seed_state WHERE key = ?', ('max_user_id',))
        result = cursor.fetchone()
        max_user_id = result[0] if result else 250
        
        cursor.execute('SELECT COUNT(*) FROM posts')
        total_posts = cursor.fetchone()[0]
        
        cursor.execute(f'SELECT COUNT(*) FROM posts WHERE id > {max_post_id}')
        new_posts = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM comments')
        total_comments = cursor.fetchone()[0]
        
        cursor.execute(f'SELECT COUNT(*) FROM comments WHERE id > {max_comment_id}')
        new_comments = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]
        
        cursor.execute(f'SELECT COUNT(*) FROM users WHERE id > {max_user_id}')
        new_users = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'status': 'ready',
            'stats': {
                'posts': {'total': total_posts, 'new': new_posts},
                'comments': {'total': total_comments, 'new': new_comments},
                'users': {'total': total_users, 'new': new_users}
            },
            'message': 'POST to /admin/reset to clean database'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(500)
def handle_500(e):
    return render_template('error.html', error=str(e), code=500), 500

# ============================================================================
# FEEDBACK / PHPMAILER REVERSE PROXY
# ============================================================================

PHPMAILER_URL = 'http://phpmailer'
MAILHOG_URL = 'http://mailhog:8025'

@app.route('/feedback')
def feedback_redirect():
    return redirect('/feedback/')

@app.route('/feedback/', defaults={'path': ''}, methods=['GET', 'POST'])
@app.route('/feedback/<path:path>', methods=['GET', 'POST'])
def feedback_proxy(path):
    """Reverse proxy to internal PHPMailer instance."""
    url = f"{PHPMAILER_URL}/{path}"
    # Forward query string
    if request.query_string:
        url += f"?{request.query_string.decode()}"
    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers={k: v for k, v in request.headers if k.lower() != 'host'},
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            stream=True,
            timeout=30
        )
        # Build response
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(k, v) for k, v in resp.raw.headers.items() if k.lower() not in excluded_headers]
        response = make_response(resp.content, resp.status_code)
        for key, value in headers:
            response.headers[key] = value
        return response
    except requests.exceptions.ConnectionError:
        return make_response("PHPMailer service is not available.", 502)
    except requests.exceptions.Timeout:
        return make_response("PHPMailer request timed out.", 504)

@app.route('/mailbox')
def mailbox_redirect():
    return redirect('/mailbox/')

@app.route('/mailbox/', defaults={'path': ''})
@app.route('/mailbox/<path:path>')
def mailbox_proxy(path):
    """Reverse proxy to MailHog web interface."""
    url = f"{MAILHOG_URL}/{path}"
    if request.query_string:
        url += f"?{request.query_string.decode()}"
    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers={k: v for k, v in request.headers if k.lower() != 'host'},
            data=request.get_data(),
            allow_redirects=False,
            stream=True,
            timeout=30
        )
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
        headers = [(k, v) for k, v in resp.raw.headers.items() if k.lower() not in excluded_headers]
        response = make_response(resp.content, resp.status_code)
        for key, value in headers:
            response.headers[key] = value
        return response
    except requests.exceptions.ConnectionError:
        return make_response("Mailbox service is not available.", 502)
    except requests.exceptions.Timeout:
        return make_response("Mailbox request timed out.", 504)

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('/app/logs', exist_ok=True)
    os.makedirs('/app/data', exist_ok=True)
    
    # Create log files
    with open('/app/logs/app.log', 'a') as f:
        f.write(f"{datetime.now()} - BlogHub started\\n")
    
    with open('/app/logs/redirects.log', 'a') as f:
        f.write(f"{datetime.now()} - Redirect log initialized\\n")
    
    # Start cleanup thread
    cleanup = threading.Thread(target=cleanup_thread, daemon=True)
    cleanup.start()
    
    # Run the app
    print("=" * 60)
    print("BlogHub - Modern Developer Blogging Platform")
    print("=" * 60)
    print(f"Starting server on http://0.0.0.0:5000")
    print("🧹 Cleanup thread started (runs every 10 minutes)")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=5000, debug=False)
