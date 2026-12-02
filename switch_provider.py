#!/usr/bin/env python3
"""
LLM Provider Switcher Tool

A convenient script to switch between different LLM providers and test them
for the multi-agent architecture review system.
"""

import os
import sys
import argparse
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from config.llm_providers import llm_config


def test_provider(provider_name: str) -> dict:
    """Test if a provider is working correctly."""
    print(f"🔧 Testing {provider_name} provider...")
    
    try:
        # Test basic connectivity
        llm = llm_config.get_llm(provider_name)
        print(f"✅ {provider_name} LLM initialized successfully")
        
        # Test with simple prompt
        print(f"🚀 Testing {provider_name} with simple prompt...")
        response = llm.invoke("Hello! Please respond with 'Architecture Review System Ready'")
        response_text = str(response)
        
        success = "ready" in response_text.lower() or "architecture" in response_text.lower()
        
        if success:
            print(f"✅ {provider_name} responded correctly: {response_text[:100]}...")
            return {'success': True, 'response': response_text}
        else:
            print(f"⚠️  {provider_name} responded but content unexpected: {response_text[:100]}...")
            return {'success': False, 'error': 'Unexpected response content', 'response': response_text}
            
    except Exception as e:
        print(f"❌ {provider_name} test failed: {str(e)}")
        return {'success': False, 'error': str(e)}


def test_all_providers() -> dict:
    """Test all available providers."""
    print("🔍 Testing all available LLM providers...\n")
    
    providers = llm_config.list_providers()
    results = {}
    
    for provider_name, description in providers.items():
        print(f"📡 {provider_name}: {description}")
        results[provider_name] = test_provider(provider_name)
        print()
    
    return results


def set_provider_env(provider: str, model: str = None):
    """Set environment variable for default provider."""
    if provider not in llm_config.list_providers():
        print(f"❌ Unknown provider: {provider}")
        print(f"Available providers: {', '.join(llm_config.list_providers().keys())}")
        return False
    
    # Update .env file
    env_file = Path('.env')
    env_content = ""
    
    if env_file.exists():
        with open(env_file, 'r') as f:
            lines = f.readlines()
        
        # Update or add DEFAULT_LLM_PROVIDER
        found = False
        for i, line in enumerate(lines):
            if line.startswith('DEFAULT_LLM_PROVIDER='):
                lines[i] = f'DEFAULT_LLM_PROVIDER={provider}\n'
                found = True
                break
        
        if not found:
            lines.append(f'DEFAULT_LLM_PROVIDER={provider}\n')
        
        # Update model if specified
        if model and provider == 'ollama':
            model_found = False
            for i, line in enumerate(lines):
                if line.startswith('OLLAMA_MODEL='):
                    lines[i] = f'OLLAMA_MODEL={model}\n'
                    model_found = True
                    break
            
            if not model_found:
                lines.append(f'OLLAMA_MODEL={model}\n')
        
        env_content = ''.join(lines)
    else:
        env_content = f'DEFAULT_LLM_PROVIDER={provider}\n'
        if model and provider == 'ollama':
            env_content += f'OLLAMA_MODEL={model}\n'
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    # Set environment variable for current session
    os.environ['DEFAULT_LLM_PROVIDER'] = provider
    if model and provider == 'ollama':
        os.environ['OLLAMA_MODEL'] = model
    
    print(f"✅ Default provider set to: {provider}")
    if model:
        print(f"✅ Model set to: {model}")
    print(f"📝 Updated .env file")
    
    return True


def interactive_mode():
    """Interactive provider selection mode."""
    print("🎛️  Interactive LLM Provider Setup")
    print("=" * 50)
    
    # Show current provider
    current_provider = os.getenv('DEFAULT_LLM_PROVIDER', 'not set')
    print(f"Current default provider: {current_provider}")
    print()
    
    # Show available providers
    providers = llm_config.list_providers()
    print("Available providers:")
    for i, (name, description) in enumerate(providers.items(), 1):
        print(f"  {i}. {name}: {description}")
    print()
    
    # Test all providers first
    test_results = test_all_providers()
    
    # Show test results summary
    print("📊 Provider Test Results:")
    for provider, result in test_results.items():
        status = "✅ WORKING" if result['success'] else "❌ FAILED"
        print(f"  {provider}: {status}")
    print()
    
    # Let user choose
    while True:
        try:
            choice = input("Enter provider number (1-3) or 'q' to quit: ").strip()
            
            if choice.lower() == 'q':
                print("👋 Goodbye!")
                return
            
            choice_num = int(choice)
            if 1 <= choice_num <= len(providers):
                provider_name = list(providers.keys())[choice_num - 1]
                
                # Check if provider is working
                if not test_results[provider_name]['success']:
                    print(f"⚠️  Warning: {provider_name} failed tests. Continue anyway? (y/n): ", end="")
                    confirm = input().strip().lower()
                    if confirm != 'y':
                        continue
                
                # For Ollama, ask for model
                model = None
                if provider_name == 'ollama':
                    print("\nAvailable Ollama models (common ones):")
                    common_models = [
                        "llama3.1:8b (Fast, 8GB RAM)",
                        "llama3.1:70b (High quality, 64GB+ RAM)",
                        "qwen2.5:14b (Balanced, 16GB RAM)",
                        "mistral-nemo (Efficient)",
                        "codellama:13b (Code-focused)"
                    ]
                    for i, model_desc in enumerate(common_models, 1):
                        print(f"  {i}. {model_desc}")
                    
                    model_choice = input("Enter model number (1-5) or model name (default: llama3.1:8b): ").strip()
                    
                    if model_choice.isdigit():
                        model_num = int(model_choice)
                        if 1 <= model_num <= 5:
                            model_names = ["llama3.1:8b", "llama3.1:70b", "qwen2.5:14b", "mistral-nemo", "codellama:13b"]
                            model = model_names[model_num - 1]
                    elif model_choice:
                        model = model_choice
                    else:
                        model = "llama3.1:8b"
                
                # Set the provider
                if set_provider_env(provider_name, model):
                    print(f"\n🎉 Successfully configured {provider_name}!")
                    if model:
                        print(f"   Model: {model}")
                    print("\nYou can now run architecture reviews with:")
                    print(f"   python src/main.py review document.pdf")
                    print(f"   python src/main.py batch")
                    return
                
            else:
                print("❌ Invalid choice. Please enter 1-3.")
        
        except ValueError:
            print("❌ Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            return


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='LLM Provider Switcher for Architecture Review System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python switch_provider.py interactive              # Interactive setup
  python switch_provider.py test                     # Test all providers
  python switch_provider.py test ollama              # Test specific provider
  python switch_provider.py set ollama               # Set default to Ollama
  python switch_provider.py set ollama llama3.1:70b # Set Ollama with specific model
  python switch_provider.py set openrouter           # Set default to OpenRouter
  python switch_provider.py set gemini               # Set default to Gemini
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Interactive command
    subparsers.add_parser('interactive', help='Interactive provider setup')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test providers')
    test_parser.add_argument('provider', nargs='?', help='Specific provider to test')
    
    # Set command
    set_parser = subparsers.add_parser('set', help='Set default provider')
    set_parser.add_argument('provider', choices=['ollama', 'openrouter', 'gemini'], help='Provider to set as default')
    set_parser.add_argument('model', nargs='?', help='Model name (for Ollama)')
    
    # Status command
    subparsers.add_parser('status', help='Show current configuration')
    
    args = parser.parse_args()
    
    if not args.command:
        # Default to interactive mode
        interactive_mode()
        return
    
    try:
        if args.command == 'interactive':
            interactive_mode()
        
        elif args.command == 'test':
            if args.provider:
                # Test specific provider
                if args.provider in llm_config.list_providers():
                    result = test_provider(args.provider)
                    if result['success']:
                        print(f"✅ {args.provider} is working correctly!")
                    else:
                        print(f"❌ {args.provider} test failed: {result.get('error', 'Unknown error')}")
                        sys.exit(1)
                else:
                    print(f"❌ Unknown provider: {args.provider}")
                    print(f"Available: {', '.join(llm_config.list_providers().keys())}")
                    sys.exit(1)
            else:
                # Test all providers
                results = test_all_providers()
                working_count = sum(1 for r in results.values() if r['success'])
                total_count = len(results)
                print(f"📊 Summary: {working_count}/{total_count} providers working")
                
                if working_count == 0:
                    print("❌ No providers are working. Check your configuration.")
                    sys.exit(1)
        
        elif args.command == 'set':
            success = set_provider_env(args.provider, args.model)
            if not success:
                sys.exit(1)
        
        elif args.command == 'status':
            print("🔍 Current Configuration:")
            print(f"  Default Provider: {os.getenv('DEFAULT_LLM_PROVIDER', 'not set')}")
            print(f"  Ollama Model: {os.getenv('OLLAMA_MODEL', 'not set')}")
            print(f"  Ollama URL: {os.getenv('OLLAMA_BASE_URL', 'not set')}")
            print(f"  OpenRouter Key: {'set' if os.getenv('OPENROUTER_API_KEY') else 'not set'}")
            print(f"  Google Key: {'set' if os.getenv('GOOGLE_API_KEY') else 'not set'}")
            
            print("\n📋 Available Providers:")
            providers = llm_config.list_providers()
            for name, desc in providers.items():
                print(f"  {name}: {desc}")
    
    except KeyboardInterrupt:
        print("\n👋 Operation cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()