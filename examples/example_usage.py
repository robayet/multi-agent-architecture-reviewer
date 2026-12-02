"""
Example Usage of Architecture Document Reviewer

This file demonstrates how to use the Architecture Document Reviewer
application programmatically with various configurations and scenarios.
"""

import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.main import ArchitectureReviewer
from src.config.llm_providers import llm_config

def example_basic_usage():
    """Basic usage example with default configuration."""
    print("=== Basic Usage Example ===")
    
    # Initialize reviewer with default settings
    reviewer = ArchitectureReviewer()
    
    # Test configuration
    print("Testing configuration...")
    test_results = reviewer.test_configuration()
    
    if test_results['errors']:
        print("Configuration issues found:")
        for error in test_results['errors']:
            print(f"  - {error}")
        return False
    
    print("Configuration test passed!")
    return True

def example_custom_provider():
    """Example using a specific LLM provider."""
    print("\n=== Custom Provider Example ===")
    
    # List available providers
    providers = llm_config.list_providers()
    print("Available providers:")
    for name, description in providers.items():
        print(f"  - {name}: {description}")
    
    # Initialize with specific provider
    try:
        reviewer = ArchitectureReviewer(llm_provider='gemini')
        print("Successfully initialized with Gemini provider")
        return True
    except Exception as e:
        print(f"Failed to initialize with Gemini: {e}")
        print("Falling back to default provider...")
        reviewer = ArchitectureReviewer()
        return True

def example_document_review():
    """Example of reviewing a document."""
    print("\n=== Document Review Example ===")
    
    # This is a mock example - in real usage, you'd have an actual PDF
    sample_doc_path = "examples/sample_architecture.pdf"
    
    if not os.path.exists(sample_doc_path):
        print(f"Sample document not found at {sample_doc_path}")
        print("To run this example, place a PDF architecture document at that path")
        return False
    
    try:
        reviewer = ArchitectureReviewer()
        
        print(f"Reviewing document: {sample_doc_path}")
        result = reviewer.review_document(
            document_path=sample_doc_path,
            output_path="examples/sample_review_report.json"
        )
        
        if result['success']:
            print("Review completed successfully!")
            
            # Display summary
            summary = result.get('summary', {})
            print(f"Overall Status: {summary.get('overall_status', 'Unknown')}")
            print(f"Gartner Alignment: {summary.get('gartner_alignment', 'Unknown')}")
            print(f"Alignment Score: {summary.get('alignment_score', 0)}%")
            
            print(f"Report saved to: examples/sample_review_report.json")
            return True
        else:
            print(f"Review failed: {result['error']}")
            return False
            
    except Exception as e:
        print(f"Error during review: {e}")
        return False

def example_system_status():
    """Example of checking system status."""
    print("\n=== System Status Example ===")
    
    try:
        reviewer = ArchitectureReviewer()
        status = reviewer.get_system_status()
        
        print("System Status:")
        print(f"  Application: {status['application']}")
        print(f"  Version: {status['version']}")
        print(f"  Current LLM Provider: {status['llm_provider']}")
        
        # Configuration test results
        config_test = status['configuration_test']
        print(f"  LLM Provider Test: {'✓' if config_test['llm_provider_test'] else '✗'}")
        print(f"  Guidelines Loaded: {'✓' if config_test['guidelines_loaded'] else '✗'}")
        print(f"  Gartner References Loaded: {'✓' if config_test['gartner_references_loaded'] else '✗'}")
        
        # Gartner summary
        gartner_summary = status['gartner_summary']
        print(f"  Total Gartner References: {gartner_summary['total_references']}")
        print(f"  Coverage Areas: {', '.join(gartner_summary['coverage_areas'])}")
        
        return True
        
    except Exception as e:
        print(f"Error getting system status: {e}")
        return False

def example_custom_paths():
    """Example using custom paths for guidelines and references."""
    print("\n=== Custom Paths Example ===")
    
    # Create example directory structure
    example_guidelines = "examples/custom_guidelines"
    example_gartner = "examples/custom_gartner"
    
    os.makedirs(example_guidelines, exist_ok=True)
    os.makedirs(example_gartner, exist_ok=True)
    
    try:
        reviewer = ArchitectureReviewer(
            guidelines_path=example_guidelines,
            gartner_reference_path=example_gartner,
            tech_components_path="examples/custom_tech_components"
        )
        
        print("Successfully initialized with custom paths:")
        print(f"  Guidelines: {example_guidelines}")
        print(f"  Gartner References: {example_gartner}")
        
        return True
        
    except Exception as e:
        print(f"Error with custom paths: {e}")
        return False

def example_agent_roles():
    """Example showing different agent roles and their capabilities."""
    print("\n=== Agent Roles Example ===")
    
    try:
        from src.agents.architecture_agents import ArchitectureReviewAgents
        
        agents = ArchitectureReviewAgents()
        available_agents = agents.get_all_agents()
        
        print("Available specialized agents:")
        for role, agent in available_agents.items():
            print(f"  - {role}: {agent.role}")
            print(f"    Goal: {agent.goal}")
            print()
        
        return True
        
    except Exception as e:
        print(f"Error demonstrating agent roles: {e}")
        return False

def create_sample_data():
    """Create sample data files for testing."""
    print("\n=== Creating Sample Data ===")
    
    # Create sample guideline content
    guidelines_dir = Path("data/guidelines")
    guidelines_dir.mkdir(parents=True, exist_ok=True)
    
    # Create a sample guideline document (as text file for demo)
    sample_guideline = guidelines_dir / "sample_guideline.txt"
    if not sample_guideline.exists():
        with open(sample_guideline, 'w') as f:
            f.write("""
Architecture Guidelines - Sample

1. Security Requirements:
   - All data must be encrypted in transit and at rest
   - Use multi-factor authentication for all administrative access
   - Implement zero-trust security principles

2. Performance Requirements:
   - Response times must be under 200ms for critical operations
   - System must support horizontal scaling
   - Implement proper caching strategies

3. Integration Requirements:
   - Use RESTful APIs with proper versioning
   - Implement circuit breaker patterns
   - Use asynchronous messaging where appropriate

4. Cloud Requirements:
   - Prefer managed services over self-hosted solutions
   - Implement infrastructure as code
   - Use multi-zone deployments for high availability
            """)
        print(f"Created sample guideline: {sample_guideline}")
    
    # Create sample Gartner reference
    gartner_dir = Path("data/gartner_reference")
    gartner_dir.mkdir(parents=True, exist_ok=True)
    
    sample_gartner = gartner_dir / "sample_reference.json"
    if not sample_gartner.exists():
        sample_data = {
            "name": "Sample Reference Architecture",
            "patterns": [
                "microservices",
                "api_gateway",
                "container_orchestration",
                "event_driven_architecture"
            ],
            "best_practices": [
                "Implement proper service boundaries",
                "Use API-first design",
                "Monitor service health",
                "Implement distributed tracing"
            ]
        }
        
        with open(sample_gartner, 'w') as f:
            json.dump(sample_data, f, indent=2)
        print(f"Created sample Gartner reference: {sample_gartner}")
    
    print("Sample data creation completed!")

def main():
    """Run all examples."""
    print("Architecture Document Reviewer - Example Usage")
    print("=" * 50)
    
    # Create sample data first
    create_sample_data()
    
    # Run examples
    examples = [
        example_basic_usage,
        example_custom_provider,
        example_system_status,
        example_custom_paths,
        example_agent_roles,
        # example_document_review,  # Commented out as it requires actual PDF
    ]
    
    results = []
    for example_func in examples:
        try:
            success = example_func()
            results.append((example_func.__name__, success))
        except Exception as e:
            print(f"Error in {example_func.__name__}: {e}")
            results.append((example_func.__name__, False))
    
    # Summary
    print("\n" + "=" * 50)
    print("Example Results Summary:")
    for name, success in results:
        status = "✓" if success else "✗"
        print(f"  {status} {name}")
    
    successful = sum(1 for _, success in results if success)
    total = len(results)
    print(f"\nSuccessful: {successful}/{total}")

if __name__ == "__main__":
    main()