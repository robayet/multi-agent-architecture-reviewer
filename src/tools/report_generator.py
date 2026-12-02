"""
Enhanced Report Generator

This module provides human-readable report generation capabilities with improved
individual agent analysis and comprehensive reporting.
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path


class EnhancedReportGenerator:
    """Enhanced report generator with human-readable output formats."""
    
    def __init__(self):
        self.template_dir = Path(__file__).parent / "templates"
        self.template_dir.mkdir(exist_ok=True)
    
    def generate_markdown_report(self, 
                                review_data: Dict[str, Any], 
                                output_path: str) -> str:
        """
        Generate a Markdown report.
        
        Args:
            review_data: The review data from the architecture review
            output_path: Path where to save the report
            
        Returns:
            Path to the generated report file
        """
        # Ensure output path has .md extension
        if not output_path.endswith('.md'):
            output_path = output_path.replace('.json', '.md').replace('.txt', '.md')
        
        # Generate report content
        content = self._generate_markdown_report(review_data)
        
        # Save the report
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return output_path
    
    def _generate_markdown_report(self, data: Dict[str, Any]) -> str:
        """Generate a Markdown formatted report."""
        report = []
        
        # Header
        report.append("# Architecture Review Report")
        report.append(f"**Generated:** {data.get('review_timestamp', datetime.now().isoformat())}")
        report.append(f"**Document:** {data.get('document_path', 'Unknown')}")
        report.append(f"**LLM Provider:** {data.get('llm_provider', 'Unknown')}")
        report.append(f"**Vision Analysis:** {'Enabled' if data.get('vision_enabled', False) else 'Disabled'}")
        report.append("")
        
        # Executive Summary
        if 'summary' in data:
            summary = data['summary']
            report.append("## Executive Summary")
            report.append(f"**Overall Status:** {summary.get('overall_status', 'Unknown')}")
            report.append(f"**Gartner Alignment:** {summary.get('gartner_alignment', 'Unknown')}")
            report.append(f"**Alignment Score:** {summary.get('alignment_score', 0)}%")
            report.append(f"**Diagrams Analyzed:** {summary.get('diagrams_analyzed', 0)}")
            report.append("")
            
            # Key Findings
            if summary.get('key_findings'):
                report.append("### Key Findings")
                for finding in summary['key_findings']:
                    report.append(f"- {finding}")
                report.append("")
            
            # Priority Recommendations
            if summary.get('priority_recommendations'):
                report.append("### Priority Recommendations")
                for i, rec in enumerate(summary['priority_recommendations'], 1):
                    report.append(f"{i}. {rec}")
                report.append("")
            
            # Agent Final Answer
            if summary.get('agent_final_answer'):
                report.append("### Agent Final Answer")
                report.append("")
                # Add the agent's final answer content
                agent_answer = summary['agent_final_answer']
                # Split into lines and format properly
                lines = agent_answer.split('\n')
                for line in lines:
                    if line.strip():
                        report.append(line)
                    else:
                        report.append("")
                report.append("")
        
        # Crew Review Results
        if 'crew_review' in data and hasattr(data['crew_review'], 'raw'):
            report.append("## Detailed Analysis")
            # Extract the actual content from the crew review
            crew_content = str(data['crew_review'].raw) if hasattr(data['crew_review'], 'raw') else str(data['crew_review'])
            report.append(crew_content)
            report.append("")
        
        # Gartner Comparison
        if 'gartner_comparison' in data:
            gartner = data['gartner_comparison']
            report.append("## Gartner Reference Analysis")
            report.append(f"**Overall Alignment:** {gartner.get('overall_alignment', 'Unknown')}")
            report.append(f"**Alignment Score:** {gartner.get('alignment_score', 0)}%")
            
            if gartner.get('recommendations'):
                report.append("### Gartner Recommendations")
                for i, rec in enumerate(gartner['recommendations'], 1):
                    priority = rec.get('priority', 'Medium')
                    report.append(f"{i}. **[{priority}]** {rec.get('recommendation', 'N/A')}")
            report.append("")
        
        # Vision Analysis
        if 'vision_analysis' in data and data['vision_analysis']:
            vision = data['vision_analysis']
            report.append("## Visual Architecture Analysis")
            if vision.get('success'):
                report.append(f"**Diagrams Processed:** {vision.get('total_diagrams', 0)}")
                if vision.get('consolidated_insights'):
                    report.append("### Visual Insights")
                    report.append(vision['consolidated_insights'])
            else:
                report.append(f"**Status:** Failed - {vision.get('error', 'Unknown error')}")
            report.append("")
        
        # Individual Agent Findings
        if 'individual_task_outputs' in data and data['individual_task_outputs']:
            report.append("## Individual Agent Analysis")
            report.append("")
            
            # Add individual task outputs (the detailed agent analysis from terminal)
            for task_output in data['individual_task_outputs']:
                agent_role = task_output.get('agent_role', 'Unknown Agent')
                output_content = task_output.get('output', '')
                
                report.append(f"### {agent_role}")
                report.append("")
                
                if output_content:
                    # Split content into lines and format properly
                    lines = output_content.split('\n')
                    for line in lines:
                        if line.strip():
                            report.append(line)
                        else:
                            report.append("")
                else:
                    report.append("No output available for this agent.")
                
                report.append("")
                report.append("---")
                report.append("")
        
        elif 'crew_review' in data:
            # Fallback to parsing crew review if individual outputs not available
            report.append("## Individual Agent Analysis")
            report.append("")
            
            # Extract individual agent findings from crew review
            crew_review = data['crew_review']
            if hasattr(crew_review, 'raw'):
                crew_content = str(crew_review.raw)
            else:
                crew_content = str(crew_review)
            
            # Parse and format the crew content for better readability
            if crew_content:
                # Filter out cost-benefit analysis and optimization sections
                filtered_content = self._filter_agent_content(crew_content)
                
                # Enhanced parsing for individual agent sections
                self._add_enhanced_agent_analysis(report, filtered_content)
            else:
                report.append("No detailed agent analysis available.")
            report.append("")
        
        # Guidelines Used
        if 'guidelines_used' in data:
            report.append("## Reference Guidelines")
            for guideline in data['guidelines_used']:
                report.append(f"- {guideline}")
            report.append("")
        
        # Footer
        report.append("---")
        report.append(f"*Report generated by Architecture Review System v1.0.0*")
        report.append(f"*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(report)
    
    def _add_enhanced_agent_analysis(self, report: List[str], content: str) -> None:
        """Add enhanced individual agent analysis to the report."""
        # Define agent role patterns to identify different agent sections
        agent_patterns = {
            'Security Architect': ['SECURITY', 'AUTHENTICATION', 'AUTHORIZATION', 'ENCRYPTION', 'THREAT', 'VULNERABILITY'],
            'Performance Architect': ['PERFORMANCE', 'SCALABILITY', 'BOTTLENECK', 'CACHING', 'LOAD', 'MONITORING'],
            'Integration Architect': ['INTEGRATION', 'API', 'MESSAGING', 'EVENT-DRIVEN', 'DATA FLOW', 'CONNECTIVITY'],
            'Compliance Architect': ['COMPLIANCE', 'REGULATORY', 'BASEL', 'MIFID', 'GDPR', 'PCI DSS', 'FINANCIAL'],
            'ITSM Expert': ['ITSM', 'SERVICE MANAGEMENT', 'CHANGE MANAGEMENT', 'INCIDENT', 'SLA', 'OPERATIONAL'],
            'Technical Architect': ['ARCHITECTURE', 'TECHNICAL', 'DESIGN', 'PATTERN', 'FRAMEWORK', 'IMPLEMENTATION']
        }
        
        # Split content into sections
        sections = content.split('\n\n')
        current_agent = None
        agent_sections = {}
        
        for section in sections:
            if not section.strip():
                continue
                
            # Check if this section belongs to a specific agent
            section_upper = section.upper()
            for agent_name, keywords in agent_patterns.items():
                if any(keyword in section_upper for keyword in keywords):
                    current_agent = agent_name
                    break
            
            # If we found an agent section, organize it
            if current_agent:
                if current_agent not in agent_sections:
                    agent_sections[current_agent] = []
                agent_sections[current_agent].append(section)
            else:
                # If no specific agent identified, add to general analysis
                if 'General Analysis' not in agent_sections:
                    agent_sections['General Analysis'] = []
                agent_sections['General Analysis'].append(section)
        
        # Add organized agent sections to report
        for agent_name, sections in agent_sections.items():
            report.append(f"### {agent_name} Analysis")
            report.append("")
            
            for section in sections:
                # Format the section content
                lines = section.strip().split('\n')
                for line in lines:
                    if line.strip():
                        # Add proper formatting
                        if line.startswith('**') and ':**' in line:
                            report.append(f"**{line.strip('*')}**")
                        elif line.startswith('- ') or line.startswith('* '):
                            report.append(f"  {line}")
                        elif line.startswith('✓') or line.startswith('✗'):
                            report.append(f"  {line}")
                        else:
                            report.append(f"  {line}")
                report.append("")
    
    def _filter_agent_content(self, content: str) -> str:
        """Filter out cost-benefit analysis and optimization sections from agent content."""
        lines = content.split('\n')
        filtered_lines = []
        skip_section = False
        
        for line in lines:
            # Check if we're starting a section to skip
            if any(keyword in line.upper() for keyword in [
                'COST-BENEFIT ANALYSIS', 'OPTIMIZATION SUMMARY', 'ROI PROJECTION',
                'IMPLEMENTATION COST', 'RISK MITIGATION VALUE', 'OPERATIONAL IMPACT',
                'REVIEW PROCESS OPTIMIZATION', 'ORIGINAL LLM CALLS', 'OPTIMIZED LLM CALLS'
            ]):
                skip_section = True
                continue
            
            # Check if we're ending a section to skip (next major section)
            if skip_section and (line.startswith('**') or line.startswith('##') or line.startswith('#')):
                skip_section = False
            
            # Only add lines if we're not in a section to skip
            if not skip_section:
                filtered_lines.append(line)
        
        return '\n'.join(filtered_lines)
