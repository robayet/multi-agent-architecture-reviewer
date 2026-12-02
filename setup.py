"""
Setup script for Architecture Document Reviewer

This script helps set up the application environment and dependencies.
"""

import os
import subprocess
import sys
from pathlib import Path

def create_directories():
    """Create necessary directories."""
    directories = [
        'data/guidelines',
        'data/gartner_reference',
        'data/tech_components',
        'tests',
        'examples',
        'reports'
    ]
    
    print("Creating directory structure...")
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✓ {directory}")

def setup_environment():
    """Set up environment file."""
    env_example = Path('.env.example')
    env_file = Path('.env')
    
    if not env_file.exists() and env_example.exists():
        print("Creating .env file from template...")
        with open(env_example, 'r') as src, open(env_file, 'w') as dst:
            dst.write(src.read())
        print("  ✓ .env file created")
        print("  ⚠️  Please edit .env file with your API keys")
    else:
        print("  ✓ .env file already exists")

def install_dependencies():
    """Install Python dependencies."""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
        print("  ✓ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Failed to install dependencies: {e}")
        return False
    return True

def check_system_requirements():
    """Check system requirements."""
    print("Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 10):
        print("  ❌ Python 3.10 or higher is required for CrewAI")
        print(f"  Current version: Python {sys.version_info.major}.{sys.version_info.minor}")
        print("  Please upgrade Python to 3.10+ and try again")
        return False
    else:
        print(f"  ✓ Python {sys.version_info.major}.{sys.version_info.minor}")
    
    # Check if pip is available
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', '--version'], 
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("  ✓ pip is available")
    except subprocess.CalledProcessError:
        print("  ❌ pip is not available")
        return False
    
    return True

def create_sample_files():
    """Create sample configuration and data files."""
    print("Creating sample files...")
    
    # Sample guideline
    guidelines_dir = Path('data/guidelines')
    sample_guideline = guidelines_dir / 'sample_security_guideline.txt'
    
    if not sample_guideline.exists():
        with open(sample_guideline, 'w') as f:
            f.write("""# Sample Security Architecture Guidelines

## Authentication & Authorization
- Implement multi-factor authentication (MFA) for all administrative access
- Use OAuth 2.0 / OpenID Connect for user authentication
- Apply principle of least privilege for access control
- Implement role-based access control (RBAC)

## Data Protection
- Encrypt all data in transit using TLS 1.3
- Encrypt sensitive data at rest using AES-256
- Implement proper key management practices
- Use database-level encryption for sensitive fields

## Network Security
- Implement network segmentation and micro-segmentation
- Use Web Application Firewall (WAF) for web applications
- Deploy Intrusion Detection/Prevention Systems (IDS/IPS)
- Implement DDoS protection mechanisms

## API Security
- Use API gateways for centralized security controls
- Implement rate limiting and throttling
- Use proper API versioning strategies
- Implement comprehensive API logging and monitoring

## Monitoring & Incident Response
- Deploy Security Information and Event Management (SIEM)
- Implement real-time security monitoring
- Establish incident response procedures
- Conduct regular security assessments and penetration testing
""")
        print(f"  ✓ Created sample guideline: {sample_guideline}")
    
    # Sample Gartner reference
    gartner_dir = Path('data/gartner_reference')
    sample_gartner = gartner_dir / 'cloud_native_reference.json'
    
    if not sample_gartner.exists():
        import json
        
        gartner_data = {
            "name": "Cloud-Native Reference Architecture",
            "version": "2024.1",
            "description": "Reference architecture for cloud-native applications",
            "patterns": [
                "microservices",
                "containerization",
                "api_gateway",
                "service_mesh",
                "event_driven_architecture",
                "cqrs_event_sourcing",
                "circuit_breaker",
                "bulkhead_pattern"
            ],
            "technologies": {
                "container_orchestration": ["Kubernetes", "Docker Swarm"],
                "service_mesh": ["Istio", "Linkerd", "Consul Connect"],
                "api_gateway": ["Kong", "Ambassador", "Istio Gateway"],
                "messaging": ["Apache Kafka", "RabbitMQ", "Amazon SQS"],
                "databases": ["PostgreSQL", "MongoDB", "Redis"],
                "monitoring": ["Prometheus", "Grafana", "Jaeger"]
            },
            "best_practices": [
                "Implement health checks for all services",
                "Use distributed tracing for observability",
                "Implement graceful shutdown procedures",
                "Use immutable infrastructure patterns",
                "Implement automated testing at all levels",
                "Use GitOps for deployment automation"
            ],
            "anti_patterns": [
                "Distributed monolith",
                "Chatty interfaces",
                "Shared databases between services",
                "Synchronous communication for non-critical operations"
            ]
        }
        
        with open(sample_gartner, 'w') as f:
            json.dump(gartner_data, f, indent=2)
        print(f"  ✓ Created sample Gartner reference: {sample_gartner}")

def test_installation():
    """Test the installation."""
    print("Testing installation...")
    
    try:
        # Test imports
        sys.path.append('src')
        from src.config.llm_providers import llm_config
        from src.main import ArchitectureReviewer
        print("  ✓ Core modules import successfully")
        
        # Test basic initialization (without API keys)
        try:
            reviewer = ArchitectureReviewer()
            print("  ✓ ArchitectureReviewer initializes")
        except Exception as e:
            print(f"  ⚠️  ArchitectureReviewer initialization warning: {e}")
        
        return True
        
    except ImportError as e:
        print(f"  ❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"  ❌ Test error: {e}")
        return False

def main():
    """Main setup function."""
    print("🏗️ Architecture Document Reviewer - Setup")
    print("=" * 50)
    
    # Check system requirements
    if not check_system_requirements():
        print("\n❌ System requirements not met. Please fix the issues and try again.")
        return False
    
    # Create directory structure
    create_directories()
    
    # Set up environment
    setup_environment()
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Failed to install dependencies. Please fix the issues and try again.")
        return False
    
    # Create sample files
    create_sample_files()
    
    # Test installation
    if not test_installation():
        print("\n⚠️  Installation test failed. The application may not work correctly.")
        print("Please check your API keys in the .env file and try running the test again.")
    
    print("\n" + "=" * 50)
    print("✅ Setup completed successfully!")
    print("\nNext steps:")
    print("1. Edit .env file with your API keys")
    print("2. Run: python src/main.py test")
    print("3. Run: python examples/example_usage.py")
    print("\nFor more information, see README.md")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)