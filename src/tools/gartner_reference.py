"""
Gartner Reference Architecture Integration

This module provides tools for integrating Gartner reference architectures
into the architecture review process.
"""

import os
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from .document_processor import MultiFormatDocumentProcessor, GuidelinesLoader

class GartnerReferenceArchitecture:
    """Class for managing Gartner reference architectures."""
    
    def __init__(self, gartner_reference_path: str):
        self.gartner_reference_path = Path(gartner_reference_path)
        self.pdf_processor = MultiFormatDocumentProcessor()
        self.reference_architectures = {}
        self.architecture_patterns = {}
    
    def load_reference_architectures(self) -> Dict[str, Any]:
        """Load all Gartner reference architecture documents."""
        if not self.gartner_reference_path.exists():
            print(f"Warning: Gartner reference path not found: {self.gartner_reference_path}")
            return {}
        
        architectures = {}
        
        # Load PDF documents
        for pdf_file in self.gartner_reference_path.glob("*.pdf"):
            try:
                arch_data = self.pdf_processor.extract_text_from_document(str(pdf_file))
                arch_name = pdf_file.stem
                architectures[arch_name] = arch_data
                print(f"Loaded Gartner reference: {arch_name}")
            except Exception as e:
                print(f"Error loading Gartner reference {pdf_file}: {str(e)}")
        
        self.reference_architectures = architectures
        return architectures
    
    def get_architecture_patterns(self) -> Dict[str, List[str]]:
        """Load base architecture patterns from external configuration file and enhance with reference architectures."""
        patterns_file = self.gartner_reference_path / "architecture_patterns.json"
        
        # Load base patterns from config file
        if not patterns_file.exists():
            print(f"Warning: Architecture patterns file not found: {patterns_file}")
            return {}
        
        try:
            with open(patterns_file, 'r') as f:
                config_data = json.load(f)
            patterns = config_data.get('patterns', {})
            print(f"Loaded base architecture patterns from: {patterns_file}")
        except Exception as e:
            print(f"Error loading architecture patterns from {patterns_file}: {str(e)}")
            return {}
        
        # Enhance patterns based on loaded reference architectures
        for arch_name, arch_data in self.reference_architectures.items():
            if 'full_text' in arch_data:
                text = arch_data['full_text'].lower()
                
                # Add patterns found in the text
                for category, pattern_list in patterns.items():
                    for pattern in pattern_list:
                        if pattern.lower() in text and pattern not in pattern_list:
                            pattern_list.append(pattern)
        
        self.architecture_patterns = patterns
        return patterns
    
    def find_relevant_references(self, architecture_text: str) -> List[Dict[str, Any]]:
        """Find relevant Gartner references based on architecture content."""
        relevant_refs = []
        
        if not self.reference_architectures:
            self.load_reference_architectures()
        
        architecture_text_lower = architecture_text.lower()
        
        for ref_name, ref_data in self.reference_architectures.items():
            relevance_score = 0
            matching_concepts = []
            
            if 'full_text' in ref_data:
                ref_text_lower = ref_data['full_text'].lower()
                
                # Check for common architecture concepts
                concepts = [
                    'microservices', 'api', 'cloud', 'database', 'security',
                    'integration', 'authentication', 'monitoring', 'scalability',
                    'performance', 'data', 'analytics', 'machine learning',
                    'artificial intelligence', 'blockchain', 'iot', 'edge computing'
                ]
                
                for concept in concepts:
                    if concept in architecture_text_lower and concept in ref_text_lower:
                        relevance_score += 1
                        matching_concepts.append(concept)
                
                # Check for technology mentions
                technologies = [
                    'kubernetes', 'docker', 'aws', 'azure', 'gcp', 'terraform',
                    'jenkins', 'gitlab', 'prometheus', 'grafana', 'elasticsearch',
                    'kafka', 'redis', 'postgresql', 'mongodb', 'react', 'angular'
                ]
                
                for tech in technologies:
                    if tech in architecture_text_lower and tech in ref_text_lower:
                        relevance_score += 2  # Technology matches are more specific
                        matching_concepts.append(tech)
            
            if relevance_score > 0:
                relevant_refs.append({
                    'reference_name': ref_name,
                    'relevance_score': relevance_score,
                    'matching_concepts': matching_concepts,
                    'reference_data': ref_data
                })
        
        # Sort by relevance score
        relevant_refs.sort(key=lambda x: x['relevance_score'], reverse=True)
        return relevant_refs
    
    def get_best_practices_for_pattern(self, pattern: str) -> List[str]:
        """Get best practices for a specific architecture pattern."""
        best_practices = {
            'microservices': [
                'Implement proper service boundaries based on business capabilities',
                'Use API-first design approach',
                'Implement distributed tracing and monitoring',
                'Design for failure with circuit breakers and retries',
                'Use containerization for deployment consistency',
                'Implement proper service discovery mechanisms'
            ],
            'api_gateway': [
                'Implement rate limiting and throttling',
                'Use API versioning strategies',
                'Implement proper authentication and authorization',
                'Monitor API performance and usage metrics',
                'Use caching for frequently accessed data',
                'Implement proper error handling and response codes'
            ],
            'data_lake': [
                'Implement proper data governance and cataloging',
                'Use tiered storage for cost optimization',
                'Implement data quality monitoring',
                'Design for both batch and real-time processing',
                'Implement proper access controls and security',
                'Use metadata management for data lineage'
            ],
            'zero_trust': [
                'Verify every user and device explicitly',
                'Use least privilege access principles',
                'Assume breach and verify explicitly',
                'Implement continuous monitoring and analytics',
                'Use encryption for data in transit and at rest',
                'Implement micro-segmentation for network security'
            ]
        }
        
        return best_practices.get(pattern.lower().replace(' ', '_'), [])
    
    def compare_with_gartner_standards(self, architecture_document: str) -> Dict[str, Any]:
        """Compare the architecture document with Gartner standards."""
        comparison_result = {
            'overall_alignment': 'Unknown',
            'alignment_score': 0,
            'aligned_patterns': [],
            'missing_patterns': [],
            'recommendations': [],
            'relevant_references': [],
            'document_analysis': {}
        }
        
        try:
            # Find relevant Gartner references
            relevant_refs = self.find_relevant_references(architecture_document)
            # Analyze document focus first
            doc_analysis = self._analyze_document_focus(architecture_document)
            comparison_result['document_analysis'] = doc_analysis
            
            # Filter to only highly relevant references (score > 2)
            highly_relevant_refs = [ref for ref in relevant_refs if ref['relevance_score'] > 2]
            comparison_result['relevant_references'] = highly_relevant_refs[:3]  # Top 3 most relevant
            
            # Focus pattern matching only on relevant categories
            relevant_patterns = self._get_relevant_patterns(doc_analysis['primary_focus'])
            doc_lower = architecture_document.lower()
            
            total_relevant_patterns = 0
            aligned_patterns = 0
            
            for category, pattern_list in relevant_patterns.items():
                for pattern in pattern_list:
                    total_relevant_patterns += 1
                    if pattern.lower() in doc_lower:
                        aligned_patterns += 1
                        comparison_result['aligned_patterns'].append({
                            'pattern': pattern,
                            'category': category,
                            'best_practices': self.get_best_practices_for_pattern(pattern)
                        })
                    else:
                        # Only suggest missing patterns if they're relevant to document focus
                        if category in doc_analysis['primary_focus'] or category in doc_analysis['secondary_focus']:
                            comparison_result['missing_patterns'].append({
                                'pattern': pattern,
                                'category': category,
                                'recommendation': f"Consider implementing {pattern} for {category} improvements"
                            })
            
            # Calculate alignment score based on relevant patterns only
            if total_relevant_patterns > 0:
                alignment_score = (aligned_patterns / total_relevant_patterns) * 100
                comparison_result['alignment_score'] = round(alignment_score, 2)
                
                if alignment_score >= 80:
                    comparison_result['overall_alignment'] = 'High'
                elif alignment_score >= 60:
                    comparison_result['overall_alignment'] = 'Medium'
                elif alignment_score >= 40:
                    comparison_result['overall_alignment'] = 'Low'
                else:
                    comparison_result['overall_alignment'] = 'Very Low'
            
            # Generate targeted recommendations based on document focus and relevant references
            for ref in highly_relevant_refs[:2]:  # Top 2 most relevant
                comparison_result['recommendations'].append({
                    'priority': 'High' if ref['relevance_score'] > 5 else 'Medium',
                    'recommendation': f"Align with {ref['reference_name']} - Focus on {', '.join(ref['matching_concepts'][:2])}",
                    'matching_concepts': ref['matching_concepts'][:3],
                    'reference': ref['reference_name']
                })
            
        except Exception as e:
            comparison_result['error'] = str(e)
        
        return comparison_result
    
    def get_reference_summary(self) -> Dict[str, Any]:
        """Get a summary of loaded Gartner references."""
        if not self.reference_architectures:
            self.load_reference_architectures()
        
        summary = {
            'total_references': len(self.reference_architectures),
            'reference_names': list(self.reference_architectures.keys()),
            'architecture_patterns': self.get_architecture_patterns(),
            'coverage_areas': []
        }
        
        # Identify coverage areas based on loaded references
        coverage_keywords = {
            'Cloud Computing': ['cloud', 'aws', 'azure', 'gcp', 'saas', 'paas', 'iaas'],
            'Data & Analytics': ['data', 'analytics', 'big data', 'data lake', 'warehouse'],
            'Security': ['security', 'cybersecurity', 'zero trust', 'identity', 'authentication'],
            'Integration': ['integration', 'api', 'microservices', 'soa', 'messaging'],
            'Digital Transformation': ['digital', 'transformation', 'modernization', 'automation'],
            'AI & Machine Learning': ['artificial intelligence', 'machine learning', 'ai', 'ml']
        }
        
        for area, keywords in coverage_keywords.items():
            for ref_name, ref_data in self.reference_architectures.items():
                if 'full_text' in ref_data:
                    text = ref_data['full_text'].lower()
                    if any(keyword in text for keyword in keywords):
                        if area not in summary['coverage_areas']:
                            summary['coverage_areas'].append(area)
                        break
        
        return summary


    def _analyze_document_focus(self, architecture_document: str) -> Dict[str, Any]:
        """Analyze document to understand its primary focus areas."""
        doc_lower = architecture_document.lower()
        
        # Updated focus area keywords with new focus areas
        focus_keywords = {
            'security': ['security', 'auth', 'identity', 'access', 'encryption', 'compliance', 'audit', 'vulnerability', 'threat', 'authentication', 'authorization'],
            'integration': ['integration', 'api', 'service', 'microservice', 'gateway', 'connector', 'interface', 'endpoint', 'messaging', 'event', 'webhook'],
            'system_ecosystem': ['ecosystem', 'platform', 'architecture', 'system', 'component', 'module', 'framework', 'infrastructure', 'solution'],
            'data': ['data', 'database', 'analytics', 'warehouse', 'lake', 'storage', 'information', 'dataset', 'pipeline', 'big data'],
            'performance': ['performance', 'scalability', 'load', 'throughput', 'latency', 'optimization', 'efficiency', 'monitoring', 'observability', 'metrics'],
            'governance': ['governance', 'policy', 'compliance', 'regulation', 'standard', 'framework', 'control', 'management', 'oversight', 'audit'],
            'automation': ['automation', 'automated', 'workflow', 'process', 'orchestration', 'deployment', 'ci/cd', 'pipeline', 'devops'],
            'platform': ['platform', 'devops', 'cicd', 'self-service', 'toolchain', 'environment', 'power platform', 'low-code', 'no-code']
        }
        
        focus_scores = {}
        for focus, keywords in focus_keywords.items():
            score = sum(1 for keyword in keywords if keyword in doc_lower)
            if score > 0:
                focus_scores[focus] = score
        
        # Sort by score to determine primary and secondary focus
        sorted_focus = sorted(focus_scores.items(), key=lambda x: x[1], reverse=True)
        
        return {
            'primary_focus': [item[0] for item in sorted_focus[:3]],  # Top 3: security, integration, system_ecosystem
            'secondary_focus': [item[0] for item in sorted_focus[3:6]],  # Next 3: data, performance, governance
            'focus_scores': focus_scores
        }
    
    def _get_relevant_patterns(self, primary_focus: List[str]) -> Dict[str, List[str]]:
        """Get architecture patterns relevant to the document's focus."""
        all_patterns = self.get_architecture_patterns()
        relevant_patterns = {}
        
        # Fixed mapping to actual pattern categories
        focus_to_patterns = {
            'security': ['security_architecture'],
            'integration': ['enterprise_integration'],
            'system_ecosystem': ['digital_platform'],
            'data': ['data_architecture'],
            'performance': ['performance_patterns'],
            'governance': ['governance_patterns'],
            'automation': ['automation_patterns'],
            'platform': ['digital_platform']
        }
        
        # Include patterns for primary focus areas
        for focus in primary_focus:
            if focus in focus_to_patterns:
                for pattern_category in focus_to_patterns[focus]:
                    if pattern_category in all_patterns:
                        relevant_patterns[pattern_category] = all_patterns[pattern_category]
        
        # Always include some core patterns if not already included
        core_categories = ['security_architecture', 'enterprise_integration']
        for category in core_categories:
            if category in all_patterns and category not in relevant_patterns:
                relevant_patterns[category] = all_patterns[category]
        
        return relevant_patterns


# Global instance for Gartner reference integration
def create_gartner_integration(gartner_reference_path: str = None) -> GartnerReferenceArchitecture:
    """Create a Gartner reference architecture integration instance."""
    path = gartner_reference_path or os.getenv('GARTNER_REFERENCE_PATH', './data/gartner_reference/')
    return GartnerReferenceArchitecture(path)