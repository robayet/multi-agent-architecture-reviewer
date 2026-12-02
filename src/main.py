"""
Architecture Document Reviewer - Main Application

This is the main entry point for the CrewAI-based architecture document review application.
It provides both CLI and programmatic interfaces for reviewing IT architecture documents.
"""

import os
import sys
import argparse
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Add src to path for imports
src_path = os.path.dirname(os.path.abspath(__file__))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Add project root to path for imports
project_root = os.path.dirname(src_path)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from config.llm_providers import llm_config
from crews.optimized_architecture_review_crew import OptimizedArchitectureReviewCrew
from tools.gartner_reference import create_gartner_integration
from tools.document_processor import GuidelinesLoader, VisualDocumentProcessor
from tools.report_generator import EnhancedReportGenerator

# Load environment variables
load_dotenv()

# Disable CrewAI telemetry to prevent connection errors
import os
os.environ['CREWAI_TELEMETRY_OPT_OUT'] = 'true'

class ArchitectureReviewer:
    """Main application class for architecture document review."""
    
    def __init__(self,
                 llm_provider: str = None,
                 guidelines_path: str = None,
                 gartner_reference_path: str = None,
                 tech_components_path: str = None,
                 enable_vision: bool = True):
        """
        Initialize the Architecture Reviewer.
        
        Args:
            llm_provider: LLM provider to use ('openrouter', 'gemini', 'ollama')
            guidelines_path: Path to guidelines directory
            gartner_reference_path: Path to Gartner reference architecture directory
            tech_components_path: Path to tech components directory
            enable_vision: Enable vision analysis for PDF diagrams
        """
        
        # Set up paths
        self.guidelines_path = guidelines_path or os.getenv('GUIDELINES_PATH', './data/guidelines/')
        self.gartner_reference_path = gartner_reference_path or os.getenv('GARTNER_REFERENCE_PATH', './data/gartner_reference/')
        self.tech_components_path = tech_components_path or os.getenv('TECH_COMPONENTS_PATH', './data/tech_components/')
        
        # Set up LLM provider
        self.llm_provider = llm_provider or os.getenv('DEFAULT_LLM_PROVIDER', 'openrouter')
        self.enable_vision = enable_vision
        
        # Initialize optimized components
        self.crew = OptimizedArchitectureReviewCrew(
            llm_provider=self.llm_provider,
            guidelines_path=self.guidelines_path,
            gartner_reference_path=self.gartner_reference_path,
            tech_components_path=self.tech_components_path
        )
        
        self.gartner_integration = create_gartner_integration(self.gartner_reference_path)
        self.guidelines_loader = GuidelinesLoader(self.guidelines_path)
        self.report_generator = EnhancedReportGenerator()
        
        # Initialize vision processor if enabled
        if self.enable_vision:
            try:
                self.visual_processor = VisualDocumentProcessor(self.llm_provider)
                print(f"Architecture Reviewer initialized with LLM provider: {self.llm_provider} (Vision enabled)")
            except Exception as e:
                print(f"Warning: Vision analysis disabled due to: {str(e)}")
                self.enable_vision = False
                self.visual_processor = None
        else:
            self.visual_processor = None
            print(f"Architecture Reviewer initialized with LLM provider: {self.llm_provider} (Vision disabled)")
    
    def test_configuration(self) -> Dict[str, Any]:
        """Test the application configuration and components."""
        test_results = {
            'llm_provider_test': False,
            'guidelines_loaded': False,
            'gartner_references_loaded': False,
            'paths_exist': {},
            'errors': []
        }
        
        try:
            # Test LLM provider
            test_results['llm_provider_test'] = llm_config.test_provider(self.llm_provider)
            if not test_results['llm_provider_test']:
                test_results['errors'].append(f"LLM provider '{self.llm_provider}' test failed")
        except Exception as e:
            test_results['errors'].append(f"LLM provider error: {str(e)}")
        
        # Test paths
        paths = {
            'guidelines': self.guidelines_path,
            'gartner_reference': self.gartner_reference_path,
            'tech_components': self.tech_components_path
        }
        
        for name, path in paths.items():
            test_results['paths_exist'][name] = os.path.exists(path)
            if not test_results['paths_exist'][name]:
                test_results['errors'].append(f"Path does not exist: {path}")
        
        # Test guidelines loading
        try:
            guidelines = self.guidelines_loader.load_all_guidelines()
            test_results['guidelines_loaded'] = len(guidelines) > 0
            test_results['guidelines_count'] = len(guidelines)
        except Exception as e:
            test_results['errors'].append(f"Guidelines loading error: {str(e)}")
        
        # Test Gartner references loading
        try:
            gartner_refs = self.gartner_integration.load_reference_architectures()
            test_results['gartner_references_loaded'] = len(gartner_refs) > 0
            test_results['gartner_references_count'] = len(gartner_refs)
        except Exception as e:
            test_results['errors'].append(f"Gartner references loading error: {str(e)}")
        
        return test_results
    
    def review_document(self, document_path: str, output_path: str = None) -> Dict[str, Any]:
        """
        Review an architecture document.
        
        Args:
            document_path: Path to the architecture document to review
            output_path: Optional path to save the review report
            
        Returns:
            Dict containing the review results
        """
        
        # Validate document path
        if not os.path.exists(document_path):
            return {
                'success': False,
                'error': f"Document not found: {document_path}",
                'document_path': document_path
            }
        
        print(f"Starting review of document: {document_path}")
        print(f"Using LLM provider: {self.llm_provider}")
        
        try:
            # Conduct the review using Optimized CrewAI (83% fewer LLM calls)
            print("🚀 Using optimized review system (83% fewer LLM calls)")
            review_result = self.crew.review_document_optimized(document_path)
            
            if not review_result['success']:
                return review_result
            
            # Add Gartner comparison and Vision analysis
            print("Performing enhanced document analysis...")
            
            # Extract document text and images for comprehensive analysis
            from tools.document_processor import MultiFormatDocumentProcessor
            doc_processor = MultiFormatDocumentProcessor()
            doc_data = doc_processor.extract_text_from_document(document_path)
            
            # Vision analysis for PDF documents
            vision_analysis = None
            if self.enable_vision and self.visual_processor and document_path.lower().endswith('.pdf'):
                print("Analyzing architecture diagrams with vision AI...")
                try:
                    vision_result = self.visual_processor.process_document_with_vision(document_path)
                    vision_analysis = vision_result.get('visual_analysis')
                    if vision_analysis and vision_analysis.get('success'):
                        print(f"✅ Vision analysis completed: {vision_analysis.get('total_diagrams', 0)} diagrams analyzed")
                    else:
                        print("⚠️ Vision analysis completed with warnings")
                except Exception as e:
                    print(f"⚠️ Vision analysis failed: {str(e)}")
                    vision_analysis = {'success': False, 'error': str(e)}
            elif self.enable_vision and not document_path.lower().endswith('.pdf'):
                vision_analysis = {'success': True, 'message': 'Vision analysis only available for PDF documents', 'total_diagrams': 0}
            
            print("Comparing with Gartner reference architectures...")
            gartner_comparison = self.gartner_integration.compare_with_gartner_standards(
                doc_data['full_text']
            )
            
            # Combine results
            final_result = {
                'success': True,
                'document_path': document_path,
                'document_type': doc_data.get('file_type', 'unknown'),
                'review_timestamp': self._get_timestamp(),
                'llm_provider': self.llm_provider,
                'vision_enabled': self.enable_vision,
                'crew_review': review_result['review_result'],
                'individual_task_outputs': review_result.get('individual_task_outputs', []),
                'gartner_comparison': gartner_comparison,
                'vision_analysis': vision_analysis,
                'guidelines_used': list(self.guidelines_loader.loaded_guidelines.keys()),
                'summary': self._create_summary(review_result['review_result'], gartner_comparison, vision_analysis)
            }
            
            # Generate default output path if not specified
            if not output_path:
                from pathlib import Path
                doc_path = Path(document_path)
                output_path = f"./reports/{doc_path.stem}_review_report.md"
            
            # Generate Markdown report
            md_path = output_path if output_path.endswith('.md') else output_path + '.md'
            
            try:
                md_report_path = self.report_generator.generate_markdown_report(
                    final_result, md_path
                )
                final_result['markdown_report_saved_to'] = md_report_path
                final_result['report_saved_to'] = md_report_path
                print(f"📄 Report saved to: {md_report_path}")
            except Exception as e:
                print(f"Warning: Could not generate Markdown report: {e}")
            
            print("Review completed successfully!")
            return final_result
            
        except Exception as e:
            error_result = {
                'success': False,
                'error': str(e),
                'document_path': document_path
            }
            print(f"Review failed: {str(e)}")
            return error_result
    
    def review_input_folder(self, input_folder: str = "./input", output_folder: str = "./reports") -> Dict[str, Any]:
        """
        Review all supported documents in the input folder.
        
        Args:
            input_folder: Path to folder containing documents to review
            output_folder: Path to folder where reports will be saved
            
        Returns:
            Dict containing results for all processed documents
        """
        
        if not os.path.exists(input_folder):
            return {
                'success': False,
                'error': f"Input folder not found: {input_folder}",
                'results': []
            }
        
        # Create output folder if it doesn't exist
        os.makedirs(output_folder, exist_ok=True)
        
        # Find all supported documents
        supported_extensions = ['.pdf', '.txt', '.doc', '.docx']
        documents = []
        
        for ext in supported_extensions:
            pattern = f"*{ext}"
            documents.extend(Path(input_folder).glob(pattern))
        
        if not documents:
            return {
                'success': False,
                'error': f"No supported documents found in {input_folder}. Supported formats: {', '.join(supported_extensions)}",
                'results': []
            }
        
        print(f"Found {len(documents)} document(s) to review:")
        for doc in documents:
            print(f"  - {doc.name}")
        
        results = []
        successful_reviews = 0
        
        for document_path in documents:
            print(f"\n{'='*60}")
            print(f"Processing: {document_path.name}")
            print('='*60)
            
            # Generate output filename
            output_filename = f"{document_path.stem}_review_report.md"
            output_path = os.path.join(output_folder, output_filename)
            
            # Review the document
            result = self.review_document(str(document_path), output_path)
            
            if result['success']:
                successful_reviews += 1
                print(f"✅ Successfully reviewed: {document_path.name}")
            else:
                print(f"❌ Failed to review: {document_path.name} - {result['error']}")
            
            results.append({
                'document_name': document_path.name,
                'document_path': str(document_path),
                'review_result': result
            })
        
        summary_result = {
            'success': True,
            'total_documents': len(documents),
            'successful_reviews': successful_reviews,
            'failed_reviews': len(documents) - successful_reviews,
            'input_folder': input_folder,
            'output_folder': output_folder,
            'results': results
        }
        
        # Generate Markdown summary report only
        try:
            summary_md_path = os.path.join(output_folder, "summary_report.md")
            md_summary_path = self.report_generator.generate_markdown_report(
                summary_result, summary_md_path
            )
            summary_result['summary_report_path'] = md_summary_path
            print(f"📊 Summary report saved: {md_summary_path}")
            
        except Exception as e:
            print(f"Warning: Could not generate Markdown summary report: {e}")
        
        print(f"\n{'='*60}")
        print("BATCH REVIEW COMPLETED")
        print('='*60)
        print(f"Total documents: {len(documents)}")
        print(f"Successful reviews: {successful_reviews}")
        print(f"Failed reviews: {len(documents) - successful_reviews}")
        print(f"Reports saved to: {output_folder}")
        if 'summary_report_path' in summary_result:
            print(f"Summary report: {summary_result['summary_report_path']}")
        
        return summary_result
    
    def _create_summary(self, crew_review: Any, gartner_comparison: Dict[str, Any], vision_analysis: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a summary of the review results including vision analysis."""
        summary = {
            'overall_status': 'Unknown',
            'key_findings': [],
            'priority_recommendations': [],
            'gartner_alignment': gartner_comparison.get('overall_alignment', 'Unknown'),
            'alignment_score': gartner_comparison.get('alignment_score', 0),
            'diagrams_analyzed': 0,
            'visual_insights': []
        }
        
        # Extract key findings from crew review
        if hasattr(crew_review, 'raw') and crew_review.raw:
            # This is a simplified extraction - you might want to enhance this
            # based on the actual structure of the crew review output
            summary['key_findings'].append("Comprehensive multi-agent review completed")
            summary['overall_status'] = 'Reviewed'
            
            # Add the agent's final answer to the summary
            crew_content = str(crew_review.raw)
            summary['agent_final_answer'] = crew_content
        
        # Add vision analysis insights
        if vision_analysis and vision_analysis.get('success'):
            summary['diagrams_analyzed'] = vision_analysis.get('total_diagrams', 0)
            
            if summary['diagrams_analyzed'] > 0:
                summary['key_findings'].append(f"Visual analysis completed on {summary['diagrams_analyzed']} architecture diagrams")
                
                # Extract insights from consolidated vision analysis
                consolidated_insights = vision_analysis.get('consolidated_insights', '')
                if consolidated_insights:
                    # Extract key points from consolidated insights
                    insights_lines = consolidated_insights.split('\n')
                    for line in insights_lines[:3]:  # Top 3 insights
                        if line.strip() and len(line.strip()) > 20:
                            summary['visual_insights'].append(line.strip())
                
                # Add vision-based recommendations
                individual_analyses = vision_analysis.get('individual_analyses', [])
                for analysis in individual_analyses[:2]:  # Top 2 analyses
                    if analysis.get('success') and analysis.get('analysis'):
                        analysis_text = analysis['analysis']
                        # Extract recommendations from analysis text
                        if 'recommend' in analysis_text.lower():
                            lines = analysis_text.split('\n')
                            for line in lines:
                                if 'recommend' in line.lower() and len(line.strip()) > 30:
                                    summary['priority_recommendations'].append(f"Visual Analysis: {line.strip()}")
                                    break
        elif vision_analysis and not vision_analysis.get('success'):
            summary['key_findings'].append("Vision analysis attempted but failed")
        
        # Add Gartner-based recommendations
        gartner_recommendations = gartner_comparison.get('recommendations', [])
        for rec in gartner_recommendations[:3]:  # Top 3 recommendations
            if rec.get('priority') == 'High':
                summary['priority_recommendations'].append(rec['recommendation'])
        
        return summary
    
    def _get_timestamp(self) -> str:
        """Get current timestamp string."""
        from datetime import datetime
        return datetime.now().isoformat()
    
    def list_available_providers(self) -> Dict[str, str]:
        """List available LLM providers."""
        return llm_config.list_providers()
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status."""
        status = {
            'application': 'Architecture Document Reviewer',
            'version': '1.0.0',
            'llm_provider': self.llm_provider,
            'available_providers': self.list_available_providers(),
            'configuration_test': self.test_configuration(),
            'gartner_summary': self.gartner_integration.get_reference_summary()
        }
        return status


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Architecture Document Reviewer using CrewAI',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py test                                    # Test configuration
  python main.py review document.pdf                    # Review single document (saves to ./reports/)
  python main.py review document.docx -o report.md    # Review DOCX and save to custom path
  python main.py review document.txt --provider ollama  # Use Ollama provider
  python main.py batch                                   # Review all documents in ./input folder
  python main.py batch --input ./docs --output ./results # Custom input/output folders
  python main.py status                                  # Show system status
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test configuration')
    test_parser.add_argument('--provider', choices=['openrouter', 'gemini', 'ollama'],
                           help='LLM provider to test')
    
    # Review command
    review_parser = subparsers.add_parser('review', help='Review architecture document')
    review_parser.add_argument('document', help='Path to architecture document (PDF, TXT, DOC, DOCX)')
    review_parser.add_argument('-o', '--output', help='Output path for review report (default: ./reports/{document_name}_review_report.md)')
    review_parser.add_argument('--provider', choices=['openrouter', 'gemini', 'ollama'],
                             help='LLM provider to use')
    review_parser.add_argument('--guidelines', help='Path to guidelines directory')
    review_parser.add_argument('--gartner', help='Path to Gartner reference directory')
    review_parser.add_argument('--no-vision', action='store_true',
                             help='Disable vision analysis for PDF diagrams')
    
    # Batch review command
    batch_parser = subparsers.add_parser('batch', help='Review all documents in input folder')
    batch_parser.add_argument('--input', default='./input', help='Input folder path (default: ./input)')
    batch_parser.add_argument('--output', default='./reports', help='Output folder path (default: ./reports)')
    batch_parser.add_argument('--provider', choices=['openrouter', 'gemini', 'ollama'],
                            help='LLM provider to use')
    batch_parser.add_argument('--guidelines', help='Path to guidelines directory')
    batch_parser.add_argument('--gartner', help='Path to Gartner reference directory')
    batch_parser.add_argument('--no-vision', action='store_true',
                            help='Disable vision analysis for PDF diagrams')
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Show system status')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        # Initialize reviewer
        enable_vision = not getattr(args, 'no_vision', False)
        reviewer = ArchitectureReviewer(
            llm_provider=args.provider if hasattr(args, 'provider') else None,
            guidelines_path=args.guidelines if hasattr(args, 'guidelines') else None,
            gartner_reference_path=args.gartner if hasattr(args, 'gartner') else None,
            enable_vision=enable_vision
        )
        
        if args.command == 'test':
            print("Testing configuration...")
            results = reviewer.test_configuration()
            print(json.dumps(results, indent=2))
            
            if results['errors']:
                print("\nErrors found:")
                for error in results['errors']:
                    print(f"  - {error}")
                sys.exit(1)
            else:
                print("\nAll tests passed!")
        
        elif args.command == 'review':
            print(f"Reviewing document: {args.document}")
            result = reviewer.review_document(args.document, args.output)
            
            if result['success']:
                print("\nReview Summary:")
                summary = result.get('summary', {})
                print(f"  Status: {summary.get('overall_status', 'Unknown')}")
                print(f"  Document Type: {result.get('document_type', 'Unknown')}")
                print(f"  Vision Enabled: {result.get('vision_enabled', False)}")
                print(f"  Diagrams Analyzed: {summary.get('diagrams_analyzed', 0)}")
                print(f"  Gartner Alignment: {summary.get('gartner_alignment', 'Unknown')}")
                print(f"  Alignment Score: {summary.get('alignment_score', 0)}%")
                
                # Show visual insights if available
                visual_insights = summary.get('visual_insights', [])
                if visual_insights:
                    print(f"  Key Visual Insights:")
                    for insight in visual_insights[:2]:  # Top 2 insights
                        print(f"    - {insight}")
                
                if args.output:
                    print(f"  Report: {result.get('report_saved_to', args.output)}")
            else:
                print(f"Review failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'batch':
            print(f"Starting batch review...")
            print(f"Input folder: {args.input}")
            print(f"Output folder: {args.output}")
            
            result = reviewer.review_input_folder(args.input, args.output)
            
            if result['success']:
                print("\nBatch Review Completed Successfully!")
                print(f"Total documents processed: {result['total_documents']}")
                print(f"Successful reviews: {result['successful_reviews']}")
                print(f"Failed reviews: {result['failed_reviews']}")
                print(f"Summary Report: {result['summary_report_path']}")
            else:
                print(f"Batch review failed: {result['error']}")
                sys.exit(1)
        
        elif args.command == 'status':
            print("System Status:")
            status = reviewer.get_system_status()
            print(json.dumps(status, indent=2, default=str))
    
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()