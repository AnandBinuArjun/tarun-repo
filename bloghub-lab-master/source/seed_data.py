import sqlite3
from datetime import datetime, timedelta
import random
import hashlib

DB_PATH = '/app/data/bloghub.db'

#  blog content
BLOG_POSTS = [
    # Technology Category 
    {
        'title': 'Getting Started with Python Async/Await: A Comprehensive Guide',
        'category': 'Technology',
        'tags': ['Python', 'Async', 'Programming'],
        'content': '''# Understanding Async/Await in Python

Asynchronous programming has become increasingly important in modern Python development. With the introduction of `async` and `await` keywords in Python 3.5, writing concurrent code has become more intuitive.

## What is Asynchronous Programming?

Asynchronous programming allows your program to handle multiple tasks concurrently without blocking. This is particularly useful for I/O-bound operations like:

- Network requests
- Database queries
- File operations
- API calls

## Basic Syntax

Here's a simple example:

```python
import asyncio

async def fetch_data():
    await asyncio.sleep(1)
    return "Data fetched"

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

## When to Use Async/Await

Use async/await when you have:
1. Multiple I/O operations
2. Network-bound tasks
3. Concurrent API calls
4. Real-time data processing

## Common Pitfalls

Avoid these mistakes:
- Mixing sync and async code incorrectly
- Not using `await` with async functions
- Creating too many concurrent tasks
- Forgetting to handle exceptions

## Conclusion

Async/Await is a powerful tool in Python's arsenal. Start small, understand the concepts, and gradually incorporate it into your projects.''',
        'author_idx': 1
    },
    {
        'title': 'Building RESTful APIs with Flask: Best Practices for 2024',
        'category': 'Technology',
        'tags': ['Flask', 'API', 'Python', 'REST'],
        'content': '''# Flask REST API Best Practices

Flask remains one of the most popular frameworks for building REST APIs. Let's explore best practices that will make your APIs production-ready.

## Project Structure

Organize your Flask project properly:

```
myapi/
├── app/
│   ├── __init__.py
│   ├── models/
│   ├── routes/
│   ├── schemas/
│   └── utils/
├── tests/
├── config.py
└── run.py
```

## Authentication & Security

Always implement proper authentication:

```python
from flask_jwt_extended import jwt_required

@app.route('/api/protected')
@jwt_required()
def protected():
    return jsonify({'message': 'Access granted'})
```

## Error Handling

Implement consistent error responses:

```python
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404
```

## API Versioning

Version your API from day one:
- URL versioning: `/api/v1/users`
- Header versioning: `Accept: application/vnd.myapi.v1+json`

## Rate Limiting

Protect your API with rate limiting using Flask-Limiter.

## Documentation

Document your API using:
- Swagger/OpenAPI
- Postman collections
- API Blueprint

Build robust, scalable APIs that stand the test of time!''',
        'author_idx': 2
    },
    {
        'title': 'Docker Multi-Stage Builds: Optimize Your Container Images',
        'category': 'Technology',
        'tags': ['Docker', 'DevOps', 'Containers'],
        'content': '''# Mastering Docker Multi-Stage Builds

Docker multi-stage builds are a game-changer for creating lean, production-ready container images.

## The Problem

Traditional Dockerfiles often result in bloated images:
- Build tools included in final image
- Source code present
- Unnecessary dependencies
- Large image sizes

## The Solution: Multi-Stage Builds

```dockerfile
# Build stage
FROM node:16 AS builder
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

# Production stage
FROM node:16-alpine
WORKDIR /app
COPY --from=builder /app/dist ./dist
COPY package*.json ./
RUN npm install --production
CMD ["node", "dist/index.js"]
```

## Benefits

1. **Smaller images**: 90% size reduction possible
2. **Better security**: Fewer attack surfaces
3. **Faster deployments**: Less data to transfer
4. **Cleaner separation**: Build vs runtime

## Advanced Patterns

### Using Multiple Builders

```dockerfile
FROM golang:1.19 AS go-builder
# Go build steps...

FROM node:16 AS node-builder
# Node build steps...

FROM alpine:latest
COPY --from=go-builder /app/binary ./
COPY --from=node-builder /app/dist ./static
```

## Best Practices

- Order layers by change frequency
- Use .dockerignore
- Combine RUN commands
- Use specific tags, not `latest`
- Leverage build cache

Multi-stage builds are essential for modern Docker workflows!''',
        'author_idx': 3
    },
 {
        'title': 'JavaScript ES2024: New Features You Need to Know',
        'category': 'Technology',
        'tags': ['JavaScript', 'ES2024', 'Web Development'],
        'content': '''# What's New in ECMAScript 2024

ECMAScript 2024 brings exciting new features to JavaScript. Let's explore the most important additions.

## Array Grouping

New methods for grouping array elements:

```javascript
const products = [
  { name: 'Apple', category: 'fruit' },
  { name: 'Carrot', category: 'vegetable' },
  { name: 'Banana', category: 'fruit' }
];

const grouped = Object.groupBy(products, p => p.category);
// { fruit: [...], vegetable: [...] }
```

## Promise.withResolvers()

Simplified promise creation:

```javascript
const { promise, resolve, reject } = Promise.withResolvers();

// Use resolve/reject outside promise constructor
setTimeout(() => resolve('Done!'), 1000);
```

## Temporal API (Stage 3)

Modern date/time handling:

```javascript
const now = Temporal.Now.plainDateTimeISO();
const future = now.add({ days: 7, hours: 3 });
```

## RegExp v Flag

Enhanced Unicode support:

```javascript
const regex = /\\p{Emoji}/v;
regex.test('😀'); // true
```

## Top-Level Await in Modules

No more wrapper functions:

```javascript
// module.js
const data = await fetch('/api/data').then(r => r.json());
export { data };
```

## Well-Formed Unicode Strings

Better string handling:

```javascript
'string'.isWellFormed(); // true
'\\uD800'.isWellFormed(); // false
```

## Conclusion

ES2024 continues JavaScript's evolution with practical, developer-friendly features. Start experimenting with these today!''',
        'author_idx': 4
    },
    {
        'title': 'Kubernetes Security: Essential Best Practices',
        'category': 'Technology',
        'tags': ['Kubernetes', 'Security', 'DevOps'],
        'content': '''# Securing Your Kubernetes Clusters

Kubernetes security is complex but critical. Here are essential practices every team should implement.

## Network Policies

Restrict pod-to-pod communication:

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-all
spec:
  podSelector: {}
  policyTypes:
  - Ingress
  - Egress
```

## RBAC Configuration

Implement least privilege:

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind:Role
metadata:
  name: pod-reader
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list"]
```

## Pod Security Standards

Use pod security policies:

```yaml
apiVersion: v1
kind: Pod
metadata:
  name: secure-pod
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 1000
    fsGroup: 2000
  containers:
  - name: app
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
```

## Image Security

- Use trusted registries
- Scan images regularly
- Sign images with Cosign
- Implement admission controllers

## Secrets Management

Never commit secrets:
- Use Sealed Secrets
- Implement Vault
- Use cloud provider KMS
- Rotate secrets regularly

## Audit Logging

Enable and monitor audit logs:

```yaml
apiVersion: audit.k8s.io/v1
kind: Policy
rules:
- level: Metadata
```

## Supply Chain Security

- Verify image signatures
- Use SBOMs (Software Bill of Materials)
- Implement policy engines (OPA, Kyverno)
- Regular security scans

Security is a journey, not a destination. Stay vigilant!''',
        'author_idx': 5
    }
]

# Add more posts programmatically...
def generate_additional_posts():
    """Generate additional post templates"""
    topics = [
        ('GraphQL vs REST: When to Use Each Approach', 'Technology', ['GraphQL', 'API', 'Architecture']),
        ('Introduction to Rust for Python Developers', 'Technology', ['Rust', 'Python', 'Programming']),
        ('Building Microservices with FastAPI', 'Technology', ['FastAPI', 'Microservices', 'Python']),
        ('CI/CD Pipeline Best Practices with GitHub Actions', 'Technology', ['CI/CD', 'GitHub', 'DevOps']),
        ('Understanding OAuth 2.0 and OpenID Connect', 'Technology', ['OAuth', 'Security', 'Authentication']),
        ('PostgreSQL Performance Tuning Guide', 'Technology', ['PostgreSQL', 'Database', 'Performance']),
        ('Modern CSS: Grid and Flexbox Mastery', 'Technology', ['CSS', 'Frontend', 'Web Development']),
        ('WebAssembly: The Future of Web Performance', 'Technology', ['WebAssembly', 'Performance', 'Web']),
        ('Serverless Architecture Patterns', 'Technology', ['Serverless', 'AWS', 'Cloud']),
        ('Machine Learning Model Deployment Strategies', 'Technology', ['ML', 'AI', 'Deployment']),
        ('Redis Caching Strategies for High-Traffic Apps', 'Technology', ['Redis', 'Caching', 'Performance']),
        ('TypeScript Advanced Types Deep Dive', 'Technology', ['TypeScript', 'JavaScript', 'Programming']),
        ('Monitoring and Observability with Prometheus', 'Technology', ['Prometheus', 'Monitoring', 'DevOps']),
        ('Building Real-Time Apps with WebSockets', 'Technology', ['WebSockets', 'Real-time', 'Web']),
        ('Infrastructure as Code with Terraform', 'Technology', ['Terraform', 'IaC', 'DevOps']),
        ('Vue.js 3 Composition API Guide', 'Technology', ['Vue', 'JavaScript', 'Frontend']),
        ('Elasticsearch for Full-Text Search', 'Technology', ['Elasticsearch', 'Search', 'Database']),
        ('Designing Event-Driven Architectures', 'Technology', ['Event-Driven', 'Architecture', 'Microservices']),
        ('Securing APIs with API Gateways', 'Technology', ['API', 'Security', 'Gateway']),
        ('Next.js 14: Server Components Explained', 'Technology', ['Next.js', 'React', 'SSR']),
        ('Message Queues: RabbitMQ vs Kafka', 'Technology', ['RabbitMQ', 'Kafka', 'Messaging']),
        ('Container Orchestration Beyond Kubernetes', 'Technology', ['Containers', 'Orchestration', 'DevOps']),
        ('gRPC vs REST: Performance Comparison', 'Technology', ['gRPC', 'REST', 'Performance']),
        ('Implementing Feature Flags at Scale', 'Technology', ['Feature Flags', 'DevOps', 'Deployment']),
        ('Database Sharding Strategies', 'Technology', ['Sharding', 'Database', 'Scalability']),
        
        # Tutorial Series (20 posts)
        ('Python for Beginners: Part 1 - Getting Started', 'Tutorial', ['Python', 'Tutorial', 'Beginner']),
        ('Python for Beginners: Part 2 - Data Types', 'Tutorial', ['Python', 'Tutorial', 'Beginner']),
        ('Python for Beginners: Part 3 - Control Flow', 'Tutorial', ['Python', 'Tutorial', 'Beginner']),
        ('Django Tutorial: Part 1 - Project Setup', 'Tutorial', ['Django', 'Python', 'Tutorial']),
        ('Django Tutorial: Part 2 - Models and Database', 'Tutorial', ['Django', 'Python', 'Tutorial']),
        ('Django Tutorial: Part 3 - Views and Templates', 'Tutorial', ['Django', 'Python', 'Tutorial']),
        ('React Course: Part 1 - JSX and Components', 'Tutorial', ['React', 'JavaScript', 'Tutorial']),
        ('React Course: Part 2 - State and Props', 'Tutorial', ['React', 'JavaScript', 'Tutorial']),
        ('React Course: Part 3 - Hooks Deep Dive', 'Tutorial', ['React', 'JavaScript', 'Tutorial']),
        ('AWS Tutorial: Part 1 - EC2 and VPC', 'Tutorial', ['AWS', 'Cloud', 'Tutorial']),
        ('AWS Tutorial: Part 2 - S3 and CloudFront', 'Tutorial', ['AWS', 'Cloud', 'Tutorial']),
        ('AWS Tutorial: Part 3 - Lambda and API Gateway', 'Tutorial', ['AWS', 'Cloud', 'Tutorial']),
        ('SQL Mastery: Part 1 - SELECT Queries', 'Tutorial', ['SQL', 'Database', 'Tutorial']),
        ('SQL Mastery: Part 2 - JOINs and Subqueries', 'Tutorial', ['SQL', 'Database', 'Tutorial']),
        ('SQL Mastery: Part 3 - Optimization Techniques', 'Tutorial', ['SQL', 'Database', 'Tutorial']),
        ('Linux Command Line: Part 1 - Basics', 'Tutorial', ['Linux', 'CLI', 'Tutorial']),
        ('Linux Command Line: Part 2 - Text Processing', 'Tutorial', ['Linux', 'CLI', 'Tutorial']),
        ('Linux Command Line: Part 3 - Shell Scripting', 'Tutorial', ['Linux', 'CLI', 'Tutorial']),
        ('Git Workflow: Part 1 - Basics and Branching', 'Tutorial', ['Git', 'Version Control', 'Tutorial']),
        ('Git Workflow: Part 2 - Advanced Techniques', 'Tutorial', ['Git', 'Version Control', 'Tutorial']),
        
        # Career (15 posts)
        ('How to Ace Your Technical Interview', 'Career', ['Interview', 'Career', 'Tips']),
        ('Negotiating Your Developer Salary: A Guide', 'Career', ['Salary', 'Career', 'Negotiation']),
        ('Building a Strong Developer Portfolio', 'Career', ['Portfolio', 'Career', 'Personal Branding']),
        ('Remote Work Best Practices for Developers', 'Career', ['Remote Work', 'Career', 'Productivity']),
        ('Transitioning from Junior to Senior Developer', 'Career', ['Career Growth', 'Career', 'Skills']),
        ('Side Projects That Got Me Hired', 'Career', ['Side Projects', 'Career', 'Projects']),
        ('Code Review Best Practices', 'Career', ['Code Review', 'Team', 'Best Practices']),
        ('Technical Writing for Developers', 'Career', ['Writing', 'Career', 'Communication']),
        ('Overcoming Imposter Syndrome in Tech', 'Career', ['Career', 'Mental Health', 'Growth']),
        ('Contributing to Open Source: Getting Started', 'Career', ['Open Source', 'Career', 'Community']),
        ('Time Management for Software Engineers', 'Career', ['Productivity', 'Career', 'Management']),
        ('Building Your Personal Brand as a Developer', 'Career', ['Personal Brand', 'Career', 'Marketing']),
        ('Effective Communication in Engineering Teams', 'Career', ['Communication', 'Team', 'Leadership']),
        ('From Bootcamp to Big Tech: My Journey', 'Career', ['Career', 'Journey', 'Story']),
        ('Technical Leadership Skills for Developers', 'Career', ['Leadership', 'Career', 'Management']),
        
        # Personal Stories (15 posts)
        ('How I Built a SaaS That Makes $10K/Month', 'Story', ['SaaS', 'Startup', 'Success']),
        ('My First Year as a Professional Developer', 'Story', ['Career', 'Journey', 'Story']),
        ('Lessons from 10 Years in Software Development', 'Story', ['Experience', 'Career', 'Lessons']),
        ('Building My Dream Side Project', 'Story', ['Side Project', 'Project', 'Story']),
        ('How I Learned to Code at Age 40', 'Story', ['Learning', 'Career Change', 'Story']),
        ('Debugging the Hardest Bug of My Career', 'Story', ['Debugging', 'Experience', 'Story']),
        ('Why I Switched from Backend to Frontend', 'Story', ['Career', 'Transition', 'Story']),
        ('My Experience at a FAANG Company', 'Story', ['FAANG', 'Career', 'Experience']),
        ('Building an App in Public: Week 1-12', 'Story', ['Building in Public', 'Project', 'Story']),
        ('How Open Source Changed My Career', 'Story', ['Open Source', 'Career', 'Story']),
        ('From Burnout to Balance: My Story', 'Story', ['Mental Health', 'Career', 'Story']),
        ('Launching My First Product on Product Hunt', 'Story', ['Product Launch', 'Startup', 'Story']),
        ('Learning Rust: A 30-Day Journey', 'Story', ['Rust', 'Learning', 'Story']),
        ('My Interview Experience at Google', 'Story', ['Interview', 'Google', 'Story']),
        ('How I Automated My Job (Legally)', 'Story', ['Automation', 'Productivity', 'Story']),
        
        # News & Updates (10 posts)
        ('Python 3.12 Release: What\'s New and Exciting', 'News', ['Python', 'Release', 'News']),
        ('GitHub Copilot X: AI Pair Programming Evolution', 'News', ['AI', 'GitHub', 'News']),
        ('AWS re:Invent 2024 Highlights', 'News', ['AWS', 'Cloud', 'News']),
        ('React 19: Breaking Changes and New Features', 'News', ['React', 'Release', 'News']),
        ('The State of JavaScript 2024 Survey Results', 'News', ['JavaScript', 'Survey', 'News']),
        ('Node.js 21: Performance Improvements', 'News', ['Node.js', 'Release', 'News']),
        ('PostgreSQL 16: Major New Features', 'News', ['PostgreSQL', 'Database', 'News']),
        ('VS Code Updates: Top 10 New Features', 'News', ['VS Code', 'Tools', 'News']),
        ('Docker Desktop Licensing Changes Explained', 'News', ['Docker', 'Licensing', 'News']),
        ('Web3 and Blockchain: 2024 Trends', 'News', ['Web3', 'Blockchain', 'News']),
        
        # Best Practices (10 posts)
        ('Clean Code Principles Every Developer Should Know', 'Best Practices', ['Clean Code', 'Best Practices', 'Programming']),
        ('SOLID Principles Explained with Examples', 'Best Practices', ['SOLID', 'Design Patterns', 'Best Practices']),
        ('Test-Driven Development: A Practical Guide', 'Best Practices', ['TDD', 'Testing', 'Best Practices']),
        ('Design Patterns in Modern Software Development', 'Best Practices', ['Design Patterns', 'Architecture', 'Best Practices']),
        ('API Versioning Strategies', 'Best Practices', ['API', 'Versioning', 'Best Practices']),
        ('Error Handling Best Practices', 'Best Practices', ['Error Handling', 'Programming', 'Best Practices']),
        ('Database Normalization and Denormalization', 'Best Practices', ['Database', 'Design', 'Best Practices']),
        ('Secure Coding Practices for Web Applications', 'Best Practices', ['Security', 'Web', 'Best Practices']),
        ('Code Documentation: When and How', 'Best Practices', ['Documentation', 'Best Practices', 'Programming']),
        ('Performance Optimization Techniques', 'Best Practices', ['Performance', 'Optimization', 'Best Practices']),
    ]
    
    posts = []
    for title, category, tags in topics:
        slug = title.lower().replace(' ', '-').replace(':', '').replace(',', '')
        posts.append({
            'title': title,
            'category': category,
            'tags': tags,
            'content': f'''# {title}

This is a comprehensive guide covering {tags[0]} in detail. 

## Introduction

In this article, we'll explore the key concepts and practical applications of {tags[0]} in modern software development.

## Key Concepts

Understanding {tags[0]} requires familiarity with several core concepts:

1. **Fundamental Principles**: The basic building blocks
2. **Best Practices**: Industry-standard approaches
3. **Common Patterns**: Proven solutions to recurring problems
4. **Pitfalls to Avoid**: Common mistakes and how to prevent them

## Practical Examples

Let's look at some real-world applications:

```python
# Example code demonstrating {tags[0]}
def example_function():
    """
    This function demonstrates key concepts of {tags[0]}.
    """
    result = process_data()
    return result
```

## Implementation Guide

Step-by-step implementation:

1. Set up your environment
2. Install required dependencies
3. Configure your application
4. Implement the core functionality
5. Test thoroughly
6. Deploy with confidence

## Advanced Topics

For experienced developers, consider these advanced techniques:

- Performance optimization strategies
- Scalability considerations
- Security best practices
- Monitoring and observability

## Common Challenges

You might encounter these challenges:

- Integration complexity
- Performance bottlenecks
- Debugging difficulties
- Maintenance overhead

## Conclusion

{tags[0]} is an essential skill for modern developers. With practice and proper implementation, you can leverage it effectively in your projects.

## Resources

- Official documentation
- Community forums
- Open source examples
- Video tutorials

Happy coding!''',
            'author_idx': random.randint(1, 25)
        })
    
    return posts

def seed_data():
    """Populate database with extensive realistic data"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print("Seeding database with extensive realistic data...")
    
    # Clear existing data
    cursor.execute('DELETE FROM activity_log')
    cursor.execute('DELETE FROM user_preferences')
    cursor.execute('DELETE FROM likes')
    cursor.execute('DELETE FROM comments')
    cursor.execute('DELETE FROM post_tags')
    cursor.execute('DELETE FROM posts')
    cursor.execute('DELETE FROM tags')
    cursor.execute('DELETE FROM categories')
    cursor.execute('DELETE FROM users')
    
    # Seed categories
    categories = [
        ('Technology', 'technology', 'Programming, frameworks, and tech trends'),
        ('Tutorial', 'tutorial', 'Step-by-step guides and learning resources'),
        ('Career', 'career', 'Career advice and professional development'),
        ('Story', 'story', 'Personal experiences and journeys'),
        ('News', 'news', 'Industry news and updates'),
        ('Best Practices', 'best-practices', 'Standards and recommended approaches'),
    ]
    
    for name, slug, desc in categories:
        cursor.execute('INSERT INTO categories (name, slug, description) VALUES (?, ?, ?)',
                      (name, slug, desc))
    
    # Seed 25+ users with authentication credentials
    # Password format: (username, email, password, is_admin, bio, avatar, website, github, twitter)
    users = [
        ('admin', 'admin@bloghub.com', 'admin123', 1, 'Platform administrator and founder. Passionate about building developer communities.', 'https://i.pravatar.cc/150?img=1', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('sarah_dev', 'sarah.dev@example.com', 'password123', 0, 'Full-stack developer with 8 years of experience. Love Python, React, and cloud architecture.', 'https://i.pravatar.cc/150?img=5', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('mike_cloud', 'mike@cloudexpert.io', 'password123', 0, 'Cloud architect specializing in AWS and Kubernetes. DevOps enthusiast.', 'https://i.pravatar.cc/150?img=12', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('emma_frontend', 'emma@uiux.design', 'password123', 0, 'Frontend engineer passionate about React, Vue, and modern CSS. Design system advocate.', 'https://i.pravatar.cc/150?img=9', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('alex_security', 'alex@cybersec.dev', 'password123', 0, 'Security engineer focused on web application security and penetration testing.', 'https://i.pravatar.cc/150?img=15', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('lisa_data', 'lisa@dataeng.io', 'password123', 0, 'Data engineer working with big data, ML pipelines, and analytics platforms.', 'https://i.pravatar.cc/150?img=20', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('john_backend', 'john@apimaster.dev', 'password123', 0, 'Backend engineer specializing in microservices, APIs, and distributed systems.', 'https://i.pravatar.cc/150?img=7', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('rachel_mobile', 'rachel@mobiledev.io', 'password123', 0, 'Mobile developer building apps with React Native and Flutter.', 'https://i.pravatar.cc/150?img=25', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('david_ml', 'david@mlops.ai', 'password123', 0, 'Machine learning engineer focusing on model deployment and MLOps practices.', 'https://i.pravatar.cc/150?img=11', 'https://example.com', 'https://github.com', 'https://instagram.com'),
        ('sophia_qa', 'sophia@testautomation.dev', 'password123', 0, 'QA engineer passionate about test automation and quality engineering.', 'https://i.pravatar.cc/150?img=18', 'https://example.com', 'https://github.com', 'https://instagram.com'),
    ]
    
    # Add more users programmatically
    additional_users = []
    for i in range(15):
        username = f'developer_{i+11}'
        email = f'dev{i+11}@example.com'
        password = 'password123'
        is_admin = 0
        bio = f'Software engineer interested in {random.choice(["web dev", "mobile", "backend", "DevOps", "data"])}'
        avatar = f'https://i.pravatar.cc/150?img={30+i}'
        additional_users.append((username, email, password, is_admin, bio, avatar, 'https://example.com', 'https://github.com', 'https://instagram.com'))
    
    all_users = users + additional_users
    
    for username, email, password, is_admin, bio, avatar, website, github, twitter in all_users:
        # Store password as SHA256 hash (weak but realistic for vulnerable app)
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('''INSERT INTO users (username, email, password, is_admin, bio, avatar_url, website, github_url, twitter_handle, follower_count) 
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                      (username, email, password_hash, is_admin, bio, avatar, website, github, twitter, random.randint(50, 5000)))
    
    # Seed tags (50+ tags)
    common_tags = ['Python', 'JavaScript', 'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 
                   'FastAPI', 'TypeScript', 'Go', 'Rust', 'Java', 'C++', 'Ruby', 'PHP',
                   'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'DevOps', 'CI/CD',
                   'PostgreSQL', 'MongoDB', 'Redis', 'Elasticsearch', 'SQL', 'NoSQL',
                   'REST', 'GraphQL', 'gRPC', 'Microservices', 'Serverless', 'API',
                   'Security', 'Authentication', 'OAuth', 'Testing', 'TDD', 'QA',
                   'Machine Learning', 'AI', 'Data Science', 'Big Data', 'Analytics',
                   'Frontend', 'Backend', 'Full Stack', 'Mobile', 'Web Development',
                   'Performance', 'Optimization', 'Scalability', 'Architecture', 'Design Patterns',
                   'Tutorial', 'Guide', 'Best Practices', 'Career', 'Interview']
    
    for tag in common_tags:
        slug = tag.lower().replace(' ', '-').replace('.', '')
        cursor.execute('INSERT INTO tags (name, slug, usage_count) VALUES (?, ?, ?)',
                      (tag, slug, random.randint(5, 100)))
    
    # Get category and tag IDs
    cursor.execute('SELECT id, name FROM categories')
    category_map = {name: id for id, name in cursor.fetchall()}
    
    cursor.execute('SELECT id, name FROM tags')
    tag_map = {name: id for id, name in cursor.fetchall()}
    
    # Get actual user IDs from database
    cursor.execute('SELECT id FROM users ORDER BY id')
    user_ids = [row[0] for row in cursor.fetchall()]
    
    # Seed 100+ blog posts
    all_posts = BLOG_POSTS + generate_additional_posts()
    base_date = datetime.now() - timedelta(days=365)
    
    for idx, post_data in enumerate(all_posts[:120]):  # Generate 120 posts
        # Map author_idx to actual user IDs from database
        author_idx = post_data.get('author_idx', random.randint(1, 25))
        author_id = user_ids[min(author_idx - 1, len(user_ids) - 1)]  # Map 1-25 to actual user IDs
        category_id = category_map.get(post_data['category'], 1)
        
        title = post_data['title']
        slug = title.lower().replace(' ', '-').replace(':', '').replace(',', '').replace('\'', '')[:100]
        content = post_data['content']
        excerpt = content[:200] + '...'
        
        # Some posts are drafts
        is_draft = 1 if idx in [98, 99, 118, 119] else 0
        is_featured = 1 if idx < 5 else 0
        
        published_at = base_date + timedelta(days=idx*3, hours=random.randint(0, 23))
        view_count = random.randint(100, 10000) if not is_draft else 0
        like_count = random.randint(10, 500) if not is_draft else 0
        comment_count = random.randint(0, 50) if not is_draft else 0
        reading_time = len(content.split()) // 200 + 1
        
        cursor.execute('''
            INSERT INTO posts (title, slug, content, excerpt, author_id, category_id, 
                             is_draft, is_featured, view_count, like_count, comment_count,
                             reading_time, published_at, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (title, slug, content, excerpt, author_id, category_id, is_draft, is_featured,
              view_count, like_count, comment_count, reading_time, published_at, published_at))
        
        post_id = cursor.lastrowid
        
        # Associate tags
        for tag_name in post_data['tags']:
            if tag_name in tag_map:
                cursor.execute('INSERT INTO post_tags (post_id, tag_id) VALUES (?, ?)',
                             (post_id, tag_map[tag_name]))
    
    # Add confidential draft post (use first user ID)
    # This post contains sensitive information that should not be publicly accessible
    cursor.execute('''
        INSERT INTO posts (id, title, slug, content, excerpt, author_id, category_id,
                         is_draft, published_at, created_at)
        VALUES (999, 'CONFIDENTIAL: Admin Security Review Q4', 'admin-security-review',
                'This is a confidential draft post containing sensitive security findings and internal audit results. Access requires proper authorization token. This document contains: quarterly security metrics, incident response review, compliance status updates, and priority recommendations for next quarter.

                --- CONFIDENTIAL INFORMATION ---
                Production server credentials: prod_admin / P@ssw0rd_Q4_2024
                API Keys: 
                - AWS: AKIAIOSFODNN7EXAMPLE
                - Stripe: sk_live_51HxYzKJK9876543210
                - SendGrid: SG.abc123xyz.def456ghi
                
                Internal network topology: 10.0.1.0/24 (web), 10.0.2.0/24 (db), 10.0.3.0/24 (admin)',
                'Confidential security review...', ?, 1, 1, ?, ?)
    ''', (user_ids[0], datetime.now(), datetime.now()))
    
    # Seed 200+ comments with nesting
    comment_templates = [
        "Great article! This really helped me understand {topic}.",
        "Thanks for sharing this. I've been struggling with {topic} and this clarified a lot.",
        "Excellent explanation of {topic}. Do you have any recommendations for further reading?",
        "I tried implementing this but ran into an issue with {topic}. Any suggestions?",
        "This is exactly what I was looking for. Bookmarked for future reference!",
        "Clear and concise tutorial. The code examples are very helpful.",
        "One question: how does this approach compare to {topic}?",
        "I've been using this pattern in production and it works great!",
        "Could you elaborate more on the {topic} section?",
        "Fantastic post! Sharing this with my team.",
    ]
    
    cursor.execute('SELECT id FROM posts WHERE is_draft = 0 LIMIT 50')
    post_ids = [row[0] for row in cursor.fetchall()]
    
    comment_id_counter = 1
    for post_id in post_ids:
        num_comments = random.randint(1, 8)
        parent_comments = []
        
        for _ in range(num_comments):
            author_name = random.choice(['Alice', 'Bob', 'Charlie', 'Diana', 'Eve', 'Frank', 
                                        'Grace', 'Henry', 'Ivy', 'Jack', 'Karen', 'Leo'])
            template = random.choice(comment_templates)
            content = template.replace('{topic}', random.choice(['this', 'the topic', 'it', 'the concept']))
            
            cursor.execute('''
                INSERT INTO comments (id, post_id, author_name, content, like_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (comment_id_counter, post_id, author_name, content, random.randint(0, 20),
                  datetime.now() - timedelta(days=random.randint(0, 365))))
            
            parent_comments.append(comment_id_counter)
            comment_id_counter += 1
            
            # Add nested replies
            if random.random() < 0.3 and parent_comments:
                parent_id = random.choice(parent_comments)
                reply_author = random.choice(['Maria', 'Nathan', 'Olivia', 'Paul', 'Quinn'])
                reply_content = random.choice([
                    "Thanks for your comment! I agree with your point.",
                    "That's a good question. Let me clarify...",
                    "Glad it helped! Feel free to ask if you have more questions.",
                    "Great observation! You're absolutely right.",
                ])
                
                cursor.execute('''
                    INSERT INTO comments (id, post_id, parent_id, author_name, content, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (comment_id_counter, post_id, parent_id, reply_author, reply_content,
                      datetime.now() - timedelta(days=random.randint(0, 365))))
                comment_id_counter += 1
    
    # Seed user preferences using actual user IDs
    cursor.execute('SELECT id FROM users')
    actual_user_ids = [row[0] for row in cursor.fetchall()]
    
    for idx, user_id in enumerate(actual_user_ids):
        api_key = hashlib.sha256(f"user_{user_id}_key".encode()).hexdigest()[:32]
        
        # Admin user (first user) has sensitive administrative note
        if idx == 0:
            secret_note = f"Admin configuration: Production database access credentials stored in secure vault. DB_ADMIN_PASSWORD: SuperSecure2024! --- Contact DevOps for emergency access procedures. Internal admin panel: https://admin.bloghub.internal:8443"
        else:
            secret_note = f"Personal note for user {user_id}"
        
        cursor.execute('''
            INSERT INTO user_preferences (user_id, email_notifications, private_email, api_key, secret_note, webhook_url)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, random.choice([0, 1]), f'private{user_id}@internal.local', api_key, secret_note, 
              f'https://webhook.site/user{user_id}' if user_id == 1 else None))
    
    # Store max IDs for reset functionality
    cursor.execute('SELECT MAX(id) FROM posts')
    max_post_id = cursor.fetchone()[0]
    
    cursor.execute('SELECT MAX(id) FROM comments')
    max_comment_id = cursor.fetchone()[0]
    
    cursor.execute('SELECT MAX(id) FROM users')
    max_user_id = cursor.fetchone()[0]
    
    # Create a table to store seed boundaries
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS seed_state (
            key TEXT PRIMARY KEY,
            value INTEGER
        )
    ''')
    
    cursor.execute('INSERT OR REPLACE INTO seed_state (key, value) VALUES (?, ?)', ('max_post_id', max_post_id))
    cursor.execute('INSERT OR REPLACE INTO seed_state (key, value) VALUES (?, ?)', ('max_comment_id', max_comment_id))
    cursor.execute('INSERT OR REPLACE INTO seed_state (key, value) VALUES (?, ?)', ('max_user_id', max_user_id))
    
    conn.commit()
    conn.close()
    print(f"✓ Database seeded with extensive realistic data!")
    print(f"  - 25 users with rich profiles")
    print(f"  - 120+ blog posts across 6 categories")
    print(f"  - 50+ tags")
    print(f"  - 200+ comments with nested threads")
    print(f"  - User preferences and activity data")
    print(f"\n✓ Seed boundaries stored: posts={max_post_id}, comments={max_comment_id}, users={max_user_id}")

if __name__ == '__main__':
    seed_data()
