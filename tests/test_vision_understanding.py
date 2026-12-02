"""
Vision Understanding Test for Multi-Agent Architecture Review

This script tests whether the agents can effectively understand and analyze
images, diagrams, and flowcharts from guideline PDFs using various vision AI providers.
"""

import os
import sys
import json
import time
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.tools.document_processor import DocumentAnalysisTool
from src.tools.vision_analysis import VisionAnalyzer, create_vision_analysis_tool


class VisionUnderstandingTester:
    """Comprehensive test suite for vision understanding capabilities."""
    
    def __init__(self, guidelines_path: str = "data/guidelines"):
        self.guidelines_path = Path(guidelines_path)
        self.test_results = {}
        self.providers_to_test = ['openrouter', 'openai', 'anthropic', 'gemini']
        self.test_pdfs = []
        
        # Ensure test results directory exists
        self.results_dir = Path("tests/results")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
    def discover_pdf_files(self) -> List[str]:
        """Discover all PDF files in the guidelines directory."""
        pdf_files = []
        if self.guidelines_path.exists():
            pdf_files = list(self.guidelines_path.glob("*.pdf"))
            pdf_files = [str(pdf) for pdf in pdf_files]
            
        print(f"Discovered {len(pdf_files)} PDF files:")
        for pdf in pdf_files:
            print(f"  - {Path(pdf).name}")
            
        self.test_pdfs = pdf_files
        return pdf_files
    
    def test_single_pdf_vision(self, pdf_path: str, provider: str) -> Dict[str, Any]:
        """Test vision analysis on a single PDF with a specific provider."""
        print(f"\n--- Testing {Path(pdf_path).name} with {provider} ---")
        
        test_result = {
            'pdf_file': Path(pdf_path).name,
            'provider': provider,
            'success': False,
            'error': None,
            'analysis_results': None,
            'performance_metrics': {},
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            # Test basic document processing first
            doc_tool = DocumentAnalysisTool(enable_vision=True, vision_provider=provider)
            
            start_time = time.time()
            
            # Extract images from PDF
            result = doc_tool.run(pdf_path, analysis_type="vision")
            
            processing_time = time.time() - start_time
            
            test_result['performance_metrics'] = {
                'processing_time_seconds': round(processing_time, 2),
                'provider_used': provider
            }
            
            if result['success']:
                vision_analysis = result.get('vision_analysis')
                
                if vision_analysis and vision_analysis.get('success'):
                    test_result['success'] = True
                    test_result['analysis_results'] = {
                        'total_diagrams_found': vision_analysis.get('total_diagrams', 0),
                        'individual_analyses': vision_analysis.get('individual_analyses', []),
                        'consolidated_insights': vision_analysis.get('consolidated_insights', ''),
                        'provider_model': vision_analysis.get('provider', 'unknown')
                    }
                    
                    # Analyze quality of results
                    test_result['quality_assessment'] = self._assess_analysis_quality(
                        vision_analysis
                    )
                    
                    print(f"✓ Successfully analyzed {vision_analysis.get('total_diagrams', 0)} diagrams")
                    
                else:
                    test_result['error'] = f"Vision analysis failed: {vision_analysis.get('error', 'Unknown error')}"
                    print(f"✗ Vision analysis failed: {test_result['error']}")
            else:
                test_result['error'] = result.get('error', 'Document processing failed')
                print(f"✗ Document processing failed: {test_result['error']}")
                
        except Exception as e:
            test_result['error'] = str(e)
            print(f"✗ Exception occurred: {test_result['error']}")
            
        return test_result
    
    def _assess_analysis_quality(self, vision_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Assess the quality of vision analysis results."""
        quality_metrics = {
            'has_diagrams': False,
            'diagram_count': 0,
            'has_individual_analysis': False,
            'has_consolidated_insights': False,
            'analysis_depth_score': 0,
            'key_elements_detected': []
        }
        
        # Check if diagrams were found
        diagram_count = vision_analysis.get('total_diagrams', 0)
        quality_metrics['diagram_count'] = diagram_count
        quality_metrics['has_diagrams'] = diagram_count > 0
        
        # Check individual analyses
        individual_analyses = vision_analysis.get('individual_analyses', [])
        quality_metrics['has_individual_analysis'] = len(individual_analyses) > 0
        
        # Check consolidated insights
        consolidated = vision_analysis.get('consolidated_insights', '')
        quality_metrics['has_consolidated_insights'] = len(consolidated.strip()) > 50
        
        # Analyze content quality
        if individual_analyses:
            quality_score = 0
            detected_elements = []
            
            for analysis in individual_analyses:
                if analysis.get('success') and analysis.get('analysis'):
                    content = analysis['analysis'].lower()
                    
                    # Check for architectural elements
                    architectural_terms = [
                        'component', 'service', 'database', 'api', 'gateway',
                        'flow', 'process', 'security', 'authentication',
                        'integration', 'interface', 'architecture', 'system',
                        'data flow', 'workflow', 'microservice', 'container'
                    ]
                    
                    for term in architectural_terms:
                        if term in content:
                            detected_elements.append(term)
                            quality_score += 1
            
            quality_metrics['analysis_depth_score'] = min(quality_score, 10)  # Cap at 10
            quality_metrics['key_elements_detected'] = list(set(detected_elements))
        
        return quality_metrics
    
    def test_specific_analysis_types(self, pdf_path: str, provider: str) -> Dict[str, Any]:
        """Test different types of analysis on a PDF."""
        print(f"\n--- Testing Analysis Types for {Path(pdf_path).name} ---")
        
        analysis_types = ['comprehensive', 'components', 'flow', 'security']
        results = {}
        
        try:
            vision_analyzer = VisionAnalyzer(provider)
            
            # First extract images from PDF
            from src.tools.document_processor import MultiFormatDocumentProcessor
            processor = MultiFormatDocumentProcessor()
            images_data = processor.extract_images_from_pdf(pdf_path)
            
            if not images_data:
                return {'error': 'No images found in PDF'}
            
            # Test each analysis type on first image
            if len(images_data) > 0:
                test_image = images_data[0]  # Use first image for testing
                
                for analysis_type in analysis_types:
                    print(f"  Testing {analysis_type} analysis...")
                    
                    try:
                        result = vision_analyzer.analyze_architecture_diagram(
                            test_image['base64'], 
                            analysis_type
                        )
                        
                        results[analysis_type] = {
                            'success': result.get('success', False),
                            'analysis_length': len(result.get('analysis', '')) if result.get('analysis') else 0,
                            'provider': result.get('provider'),
                            'error': result.get('error')
                        }
                        
                        if result.get('success'):
                            print(f"    ✓ {analysis_type}: {results[analysis_type]['analysis_length']} chars")
                        else:
                            print(f"    ✗ {analysis_type}: {result.get('error', 'Failed')}")
                            
                    except Exception as e:
                        results[analysis_type] = {
                            'success': False,
                            'error': str(e)
                        }
                        print(f"    ✗ {analysis_type}: Exception - {str(e)}")
            
        except Exception as e:
            return {'error': f'Failed to test analysis types: {str(e)}'}
            
        return results
    
    def run_comprehensive_test(self) -> Dict[str, Any]:
        """Run comprehensive vision understanding tests."""
        print("🧪 Starting Comprehensive Vision Understanding Test")
        print("=" * 60)
        
        # Discover PDF files
        pdf_files = self.discover_pdf_files()
        
        if not pdf_files:
            return {
                'success': False,
                'error': 'No PDF files found in guidelines directory',
                'results': {}
            }
        
        comprehensive_results = {
            'test_summary': {
                'total_pdfs_tested': len(pdf_files),
                'providers_tested': [],
                'test_start_time': datetime.now().isoformat(),
                'test_completion_time': None
            },
            'provider_results': {},
            'pdf_results': {},
            'overall_assessment': {}
        }
        
        # Test each provider
        for provider in self.providers_to_test:
            print(f"\n🔍 Testing Provider: {provider.upper()}")
            print("-" * 40)
            
            provider_results = {
                'provider': provider,
                'success': False,
                'tested_pdfs': 0,
                'successful_analyses': 0,
                'total_diagrams_analyzed': 0,
                'average_processing_time': 0,
                'pdf_results': {},
                'error': None
            }
            
            processing_times = []
            successful_tests = 0
            total_diagrams = 0
            
            # Test provider availability first
            try:
                test_analyzer = VisionAnalyzer(provider)
                provider_available = True
                print(f"✓ Provider {provider} is available")
            except Exception as e:
                provider_available = False
                provider_results['error'] = f"Provider not available: {str(e)}"
                print(f"✗ Provider {provider} not available: {str(e)}")
                comprehensive_results['provider_results'][provider] = provider_results
                continue
            
            if provider_available:
                comprehensive_results['test_summary']['providers_tested'].append(provider)
                
                # Test each PDF with this provider
                for pdf_path in pdf_files:
                    pdf_name = Path(pdf_path).name
                    print(f"\n  📄 Testing: {pdf_name}")
                    
                    # Basic vision test
                    pdf_result = self.test_single_pdf_vision(pdf_path, provider)
                    provider_results['pdf_results'][pdf_name] = pdf_result
                    
                    if pdf_result['success']:
                        successful_tests += 1
                        processing_times.append(pdf_result['performance_metrics']['processing_time_seconds'])
                        total_diagrams += pdf_result['analysis_results']['total_diagrams_found']
                        
                        # Test different analysis types on successful PDFs
                        if pdf_result['analysis_results']['total_diagrams_found'] > 0:
                            analysis_types_result = self.test_specific_analysis_types(pdf_path, provider)
                            pdf_result['analysis_types_test'] = analysis_types_result
                
                # Calculate provider statistics
                provider_results['tested_pdfs'] = len(pdf_files)
                provider_results['successful_analyses'] = successful_tests
                provider_results['total_diagrams_analyzed'] = total_diagrams
                provider_results['success'] = successful_tests > 0
                
                if processing_times:
                    provider_results['average_processing_time'] = round(
                        sum(processing_times) / len(processing_times), 2
                    )
            
            comprehensive_results['provider_results'][provider] = provider_results
        
        # Calculate overall assessment
        comprehensive_results['test_summary']['test_completion_time'] = datetime.now().isoformat()
        comprehensive_results['overall_assessment'] = self._generate_overall_assessment(
            comprehensive_results
        )
        
        # Save results
        self._save_test_results(comprehensive_results)
        
        return comprehensive_results
    
    def _generate_overall_assessment(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate overall assessment of vision capabilities."""
        assessment = {
            'vision_capability_score': 0,
            'best_performing_provider': None,
            'providers_working': [],
            'providers_failed': [],
            'total_diagrams_found': 0,
            'pdfs_with_diagrams': 0,
            'recommendations': []
        }
        
        working_providers = []
        failed_providers = []
        provider_scores = {}
        total_diagrams = 0
        pdfs_with_diagrams = set()
        
        for provider, results_data in results['provider_results'].items():
            if results_data['success']:
                working_providers.append(provider)
                
                # Calculate provider score
                score = 0
                score += results_data['successful_analyses'] * 20  # 20 points per successful analysis
                score += results_data['total_diagrams_analyzed'] * 5  # 5 points per diagram
                if results_data['average_processing_time'] > 0:
                    score += max(0, 20 - results_data['average_processing_time'])  # Speed bonus
                
                provider_scores[provider] = score
                total_diagrams += results_data['total_diagrams_analyzed']
                
                # Count PDFs with diagrams
                for pdf_name, pdf_result in results_data['pdf_results'].items():
                    if pdf_result.get('success') and pdf_result.get('analysis_results', {}).get('total_diagrams_found', 0) > 0:
                        pdfs_with_diagrams.add(pdf_name)
            else:
                failed_providers.append(provider)
        
        assessment['providers_working'] = working_providers
        assessment['providers_failed'] = failed_providers
        assessment['total_diagrams_found'] = total_diagrams
        assessment['pdfs_with_diagrams'] = len(pdfs_with_diagrams)
        
        if provider_scores:
            best_provider = max(provider_scores, key=provider_scores.get)
            assessment['best_performing_provider'] = {
                'name': best_provider,
                'score': provider_scores[best_provider]
            }
            
            # Calculate overall capability score (0-100)
            max_possible_score = results['test_summary']['total_pdfs_tested'] * 100
            actual_score = sum(provider_scores.values()) / len(provider_scores) if provider_scores else 0
            assessment['vision_capability_score'] = min(100, int((actual_score / max_possible_score) * 100)) if max_possible_score > 0 else 0
        
        # Generate recommendations
        recommendations = []
        if len(working_providers) == 0:
            recommendations.append("❌ No vision providers are working. Check API keys and dependencies.")
        elif len(working_providers) < len(self.providers_to_test):
            recommendations.append(f"⚠️ Only {len(working_providers)}/{len(self.providers_to_test)} providers working. Consider fixing failed providers.")
        else:
            recommendations.append("✅ All vision providers are operational.")
        
        if total_diagrams == 0:
            recommendations.append("❌ No diagrams detected in any PDFs. Check if PDFs contain visual content.")
        elif total_diagrams < len(pdfs_with_diagrams) * 2:
            recommendations.append("⚠️ Few diagrams detected. Consider improving PDF quality or vision analysis prompts.")
        else:
            recommendations.append("✅ Good diagram detection across PDFs.")
        
        if assessment['vision_capability_score'] < 30:
            recommendations.append("❌ Low vision capability score. Review system configuration and API access.")
        elif assessment['vision_capability_score'] < 70:
            recommendations.append("⚠️ Moderate vision capability. Consider optimizing for better performance.")
        else:
            recommendations.append("✅ Excellent vision capability for diagram analysis.")
        
        assessment['recommendations'] = recommendations
        
        return assessment
    
    def _save_test_results(self, results: Dict[str, Any]) -> None:
        """Save test results to file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = self.results_dir / f"vision_test_results_{timestamp}.json"
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Test results saved to: {results_file}")
    
    def print_summary_report(self, results: Dict[str, Any]) -> None:
        """Print a formatted summary report."""
        print("\n" + "=" * 60)
        print("🧪 VISION UNDERSTANDING TEST SUMMARY REPORT")
        print("=" * 60)
        
        # Test Overview
        summary = results['test_summary']
        print(f"\n📊 Test Overview:")
        print(f"   PDFs Tested: {summary['total_pdfs_tested']}")
        print(f"   Providers Tested: {', '.join(summary['providers_tested'])}")
        print(f"   Test Duration: {summary['test_start_time']} - {summary['test_completion_time']}")
        
        # Provider Performance
        print(f"\n🔍 Provider Performance:")
        for provider, data in results['provider_results'].items():
            if data['success']:
                print(f"   ✅ {provider.upper()}:")
                print(f"      - Successful Analyses: {data['successful_analyses']}/{data['tested_pdfs']}")
                print(f"      - Diagrams Analyzed: {data['total_diagrams_analyzed']}")
                print(f"      - Avg Processing Time: {data['average_processing_time']}s")
            else:
                print(f"   ❌ {provider.upper()}: {data.get('error', 'Failed')}")
        
        # Overall Assessment
        assessment = results['overall_assessment']
        print(f"\n📈 Overall Assessment:")
        print(f"   Vision Capability Score: {assessment['vision_capability_score']}/100")
        print(f"   Total Diagrams Found: {assessment['total_diagrams_found']}")
        print(f"   PDFs with Diagrams: {assessment['pdfs_with_diagrams']}")
        
        if assessment['best_performing_provider']:
            print(f"   Best Provider: {assessment['best_performing_provider']['name']} (Score: {assessment['best_performing_provider']['score']})")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        for rec in assessment['recommendations']:
            print(f"   {rec}")
        
        print("\n" + "=" * 60)


def main():
    """Run the vision understanding test."""
    print("🔬 Multi-Agent Architecture Review - Vision Understanding Test")
    print("=" * 60)
    
    # Initialize tester
    tester = VisionUnderstandingTester()
    
    # Run comprehensive test
    results = tester.run_comprehensive_test()
    
    # Print summary report
    tester.print_summary_report(results)
    
    # Return success status
    if results['overall_assessment']['vision_capability_score'] > 50:
        print("\n✅ Vision understanding test PASSED!")
        return True
    else:
        print("\n❌ Vision understanding test FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)