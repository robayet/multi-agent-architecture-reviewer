"""
Architecture Review Crew

This module defines the CrewAI crew and tasks for conducting comprehensive
architecture document reviews using multiple specialized agents.
"""

from crewai import Crew, Task, Process
from typing import List, Dict, Any, Optional
from src.agents.architecture_agents import ArchitectureReviewAgents
from src.tools.document_processor import GuidelinesLoader
import os

class ArchitectureReviewTasks:
    """Factory class for creating architecture review tasks."""
    
    def __init__(self, guidelines_path: str, gartner_reference_path: str, tech_components_path: str):
        self.guidelines_loader = GuidelinesLoader(guidelines_path)
        self.gartner_reference_path = gartner_reference_path
        self.tech_components_path = tech_components_path
        
        # Load guidelines on initialization
        try:
            self.guidelines = self.guidelines_loader.load_all_guidelines()
        except Exception as e:
            print(f"Warning: Could not load guidelines: {e}")
            self.guidelines = {}
    
    def create_document_analysis_task(self, document_path: str, agent) -> Task:
        """Create a task for initial document analysis."""
        return Task(
            description=f"""
            Analyze the architecture document located at: {document_path}
            
            Your analysis should include:
            1. Document structure and completeness
            2. Architecture components identification
            3. Technology stack analysis
            4. Initial assessment of architecture patterns used
            5. Key findings and areas that require detailed review
            
            Extract and summarize:
            - Executive summary
            - Architecture overview
            - Technical components
            - Integration points
            - Security considerations mentioned
            - Performance requirements
            - Scalability considerations
            
            Provide a structured analysis that will be used by other specialized agents.
            """,
            agent=agent,
            expected_output="Detailed document analysis with structured findings and component identification"
        )
    
    def create_security_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for security architecture review."""
        return Task(
            description=f"""
            Conduct a comprehensive security review of the architecture document at: {document_path}
            
            Use the available guidelines and reference architectures to evaluate:
            
            1. **Security Architecture Assessment:**
               - Authentication and authorization mechanisms
               - Data encryption (at rest and in transit)
               - Network security controls
               - API security measures
               - Identity and access management
            
            2. **Threat Analysis:**
               - Potential security vulnerabilities
               - Attack vectors and threat scenarios
               - Security boundaries and trust zones
               - Data flow security analysis
            
            3. **Compliance Evaluation:**
               - Regulatory compliance requirements
               - Industry standard alignment
               - Data privacy and protection measures
               - Audit and monitoring capabilities
            
            4. **Security Best Practices:**
               - Security by design principles
               - Zero trust architecture considerations
               - Incident response capabilities
               - Security testing and validation
            
            Compare findings against loaded guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide specific recommendations for security improvements.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Comprehensive security assessment with identified vulnerabilities, compliance gaps, and specific security recommendations"
        )
    
    def create_technical_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for technical architecture review."""
        return Task(
            description=f"""
            Perform a detailed technical review of the architecture document at: {document_path}
            
            Evaluate the following technical aspects:
            
            1. **Architecture Patterns and Principles:**
               - Design patterns used (microservices, monolithic, serverless, etc.)
               - SOLID principles adherence
               - Separation of concerns
               - Modularity and maintainability
            
            2. **Technology Stack Assessment:**
               - Technology choices and justifications
               - Version compatibility and support lifecycle
               - Technology maturity and community support
               - Learning curve and team expertise requirements
            
            3. **System Design Evaluation:**
               - Component interaction and dependencies
               - Service boundaries and interfaces
               - Data flow and processing logic
               - Error handling and fault tolerance
            
            4. **Scalability and Flexibility:**
               - Horizontal and vertical scaling capabilities
               - Future extensibility considerations
               - Technology evolution adaptability
               - Configuration management approaches
            
            Reference available guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide technical recommendations and identify potential technical risks.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Technical architecture assessment with pattern analysis, technology evaluation, and technical recommendations"
        )
    
    def create_performance_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for performance and scalability review."""
        return Task(
            description=f"""
            Analyze the performance and scalability aspects of the architecture document at: {document_path}
            
            Focus on the following areas:
            
            1. **Performance Requirements Analysis:**
               - Response time requirements and expectations
               - Throughput and transaction volume requirements
               - Concurrent user capacity
               - Peak load handling capabilities
            
            2. **Scalability Assessment:**
               - Horizontal scaling strategies
               - Vertical scaling limitations
               - Auto-scaling mechanisms and triggers
               - Load distribution and balancing
            
            3. **Performance Optimization:**
               - Caching strategies and implementation
               - Database optimization opportunities
               - CDN and content delivery optimization
               - Asynchronous processing capabilities
            
            4. **Monitoring and Observability:**
               - Performance monitoring and alerting
               - Application performance management (APM)
               - Distributed tracing capabilities
               - Metrics collection and analysis
            
            5. **Bottleneck Identification:**
               - Potential performance bottlenecks
               - Resource constraints and limitations
               - Network latency considerations
               - Database performance implications
            
            Use guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide performance optimization recommendations and scalability strategies.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Performance and scalability analysis with bottleneck identification and optimization recommendations"
        )
    
    def create_integration_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for integration architecture review."""
        return Task(
            description=f"""
            Review the integration aspects of the architecture document at: {document_path}
            
            Evaluate integration patterns and strategies:
            
            1. **API Design and Management:**
               - RESTful API design principles
               - GraphQL implementation considerations
               - API versioning and lifecycle management
               - API gateway and management strategies
            
            2. **Integration Patterns:**
               - Synchronous vs asynchronous communication
               - Event-driven architecture implementation
               - Message queue and streaming patterns
               - Batch processing and ETL/ELT workflows
            
            3. **Data Integration:**
               - Data format standardization
               - Data transformation and mapping
               - Real-time vs batch data integration
               - Data quality and validation mechanisms
            
            4. **External System Integration:**
               - Third-party service integration
               - Legacy system integration strategies
               - Partner and vendor API integration
               - External data source connectivity
            
            5. **Error Handling and Resilience:**
               - Circuit breaker patterns
               - Retry mechanisms and backoff strategies
               - Dead letter queue handling
               - Integration monitoring and alerting
            
            Reference guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide integration recommendations and identify potential integration risks.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Integration architecture assessment with pattern evaluation and integration recommendations"
        )
    
    def create_compliance_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for banking/financial regulatory compliance review."""
        return Task(
            description=f"""
            Conduct a specialized banking and financial services regulatory compliance review of the architecture document at: {document_path}
            
            **FOCUS: Banking & Financial Services Regulatory Compliance Only**
            
            Assess compliance with financial industry regulations and standards:
            
            1. **Core Financial Regulations:**
               - **Basel III/IV**: Capital requirements, liquidity coverage, risk management
               - **MiFID II/MiFIR**: Investment services, transaction reporting, best execution
               - **PSD2**: Payment services, open banking, strong customer authentication
               - **GDPR**: Financial data protection, customer consent, right to be forgotten
               - **PCI DSS**: Payment card data security standards
               - **AML/CTF**: Anti-money laundering and counter-terrorism financing
            
            2. **Regional Financial Compliance:**
               - **EU**: EMIR, CRR/CRD IV, Insurance Distribution Directive (IDD)
               - **US**: SOX financial reporting, Dodd-Frank, FFIEC guidelines
               - **Nordic/Swedish**: Finansinspektionen requirements, GDPR implementation
               - **Cross-border**: Data residency, transfer mechanisms, regulatory reporting
            
            3. **Financial Data Governance:**
               - **Customer Data Protection**: Financial customer information security
               - **Transaction Data Integrity**: Payment and trading data accuracy
               - **Financial Reporting Data**: SOX compliance for financial systems
               - **Risk Data Aggregation**: BCBS 239 principles for risk data
               - **Data Retention**: Financial record keeping requirements
            
            4. **Financial Systems Security Standards:**
               - **ISO 27001/27002**: Information security for financial institutions
               - **NIST Financial Services**: Cybersecurity framework for financial services
               - **SWIFT CSP**: Customer Security Programme for payment systems
               - **Open Banking Security**: PSD2 security requirements
            
            5. **Regulatory Reporting & Audit:**
               - **Regulatory Reporting**: COREP, FINREP, transaction reporting
               - **Audit Trail Requirements**: Financial transaction traceability
               - **Supervisory Technology**: RegTech compliance automation
               - **Stress Testing Compliance**: Risk scenario modeling requirements
            
            6. **Operational Resilience (Financial Focus):**
               - **Business Continuity**: Critical financial service availability
               - **Cyber Resilience**: Financial sector cyber threat response
               - **Third-Party Risk**: Financial services vendor risk management
               - **Operational Risk**: Basel operational risk management
            
            **Exclude from this review** (covered by ITSM Expert):
            - Operational change management processes
            - Service level management
            - Incident management procedures
            - General IT governance frameworks
            
            Reference available guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide specific financial regulatory compliance assessment and remediation recommendations.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Banking and financial services regulatory compliance assessment with specific regulatory gap analysis and remediation recommendations"
        )
    
    def create_itsm_review_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for ITSM (IT Service Management) operational review focused on service delivery."""
        return Task(
            description=f"""
            Conduct a comprehensive ITSM (IT Service Management) operational review of the architecture document at: {document_path}
            
            **FOCUS: Operational Service Management & Service Delivery**
            
            Evaluate operational aspects and service management capabilities:
            
            1. **Change Management (Operational Focus):**
               - **Change Classification & Criticality**: Normal, standard, emergency, major changes
               - **Change Advisory Board (CAB)** processes and workflows
               - **Change Impact Assessment**: Business impact, technical risk, rollback procedures
               - **Change Calendar & Scheduling**: Maintenance windows, service dependencies
               - **Change Automation**: Infrastructure as Code, automated deployments
               - **Change Success Criteria**: Validation checkpoints, acceptance criteria
            
            2. **Incident Management (Service Delivery Focus):**
               - **Incident Classification**: P1/P2/P3/P4 priority matrix for financial services
               - **Service Criticality Classes**: Critical/High/Medium/Low business impact
               - **Escalation Procedures**: Technical and management escalation paths
               - **Communication Protocols**: Stakeholder notification, status updates
               - **Resolution Timeframes**: Target resolution times per service class
               - **Post-Incident Review**: Root cause analysis, improvement actions
            
            3. **Problem Management (Proactive Service Management):**
               - **Problem Identification**: Trend analysis, recurring incident patterns
               - **Known Error Database**: Workarounds, permanent fixes
               - **Problem Prioritization**: Service impact vs. effort analysis
               - **Vendor Coordination**: Third-party problem escalation
               - **Problem Closure**: Verification, documentation, lessons learned
            
            4. **Service Level Management:**
               - **Service Catalog**: Business service definitions, service offerings
               - **SLA Framework**: Availability, performance, recovery targets
               - **OLA Structure**: Internal team responsibilities and commitments
               - **UC Management**: Supplier performance monitoring
               - **Service Reporting**: Dashboard, metrics, trend analysis
               - **SLA Review Cycles**: Performance reviews, target adjustments
            
            5. **Availability & Continuity Management:**
               - **High Availability Design**: Redundancy, failover, load balancing
               - **Service Dependencies**: Critical path analysis, single points of failure
               - **Maintenance Strategy**: Planned maintenance, zero-downtime deployments
               - **Business Continuity**: Disaster recovery, business impact analysis
               - **Recovery Procedures**: RTO/RPO targets, recovery testing
            
            6. **Capacity & Performance Management:**
               - **Capacity Planning**: Growth forecasting, resource scaling
               - **Performance Monitoring**: Real-time metrics, alerting thresholds
               - **Capacity Optimization**: Resource utilization, cost optimization
               - **Peak Load Management**: Trading hours, month-end processing
               - **Trend Analysis**: Historical performance, growth patterns
            
            7. **Configuration & Asset Management:**
               - **CMDB Structure**: CI relationships, service mapping
               - **Asset Lifecycle**: Procurement, deployment, retirement
               - **Configuration Control**: Baseline management, change tracking
               - **Service Mapping**: Business service to IT component relationships
               - **Discovery & Reconciliation**: Automated CI discovery, data accuracy
            
            8. **Operational Monitoring & Alerting:**
               - **Service Monitoring**: End-to-end service health checks
               - **Alert Management**: Intelligent alerting, noise reduction
               - **Dashboard Strategy**: Operations dashboards, executive reporting
               - **Event Correlation**: Automated incident creation, root cause linking
               - **Observability**: Logging, metrics, tracing integration
            
            **ITSM Validation Checkpoints:**
            - ✓ Service criticality classification defined
            - ✓ Change management procedures documented
            - ✓ Incident response procedures established
            - ✓ SLA targets specified for each service tier
            - ✓ Monitoring and alerting strategy defined
            - ✓ Recovery procedures and RTO/RPO specified
            - ✓ Configuration management approach outlined
            - ✓ Operational runbooks and procedures referenced
            
            **Exclude from this review** (covered by Compliance Architect):
            - Specific regulatory compliance requirements (Basel, MiFID, etc.)
            - Financial reporting compliance
            - Regulatory audit requirements
            - Industry-specific regulations
            
            Reference available guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide operational ITSM recommendations focused on service delivery excellence and operational efficiency.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="ITSM operational assessment with service delivery evaluation, operational procedures validation, and service management recommendations"
        )
    
    def create_architecture_validation_task(self, document_path: str, agent, context_tasks: List[Task] = None) -> Task:
        """Create a task for architecture validation with specific checkpoints."""
        return Task(
            description=f"""
            Conduct specific architecture validation checks for the document at: {document_path}
            
            **ARCHITECTURE CHANGE PROCESS VALIDATION:**
            
            Based on the Enterprise Architectural Change Process guidelines, validate the following checkpoints:
            
            1. **Process Adherence Validation:**
               ✓ Architecture Change Request (ACR) completeness
               ✓ Required stakeholder approvals identified
               ✓ Architecture review board requirements met
               ✓ Risk assessment documented according to Enterprise standards
               ✓ Impact assessment on existing systems completed
               ✓ Integration with enterprise architecture roadmap
               ✓ Compliance with Enterprise architecture principles
            
            2. **Documentation Validation:**
               ✓ Architecture diagrams meet Enterprise standards
               ✓ Technical specifications completeness
               ✓ Security architecture documentation
               ✓ Integration specifications documented
               ✓ Operational requirements specified
               ✓ Testing strategy and acceptance criteria defined
               ✓ Implementation roadmap and milestones
            
            3. **Governance Validation:**
               ✓ Architecture governance checkpoints identified
               ✓ Decision approval workflow defined
               ✓ Review cycle scheduling planned
               ✓ Architecture debt management approach
               ✓ Technology standard compliance verification
               ✓ Enterprise architecture alignment confirmation
            
            **ITSM OPERATIONAL VALIDATION:**
            
            Validate specific ITSM findings and operational readiness:
            
            4. **Service Criticality Validation:**
               ✓ Service criticality classification defined (Critical/High/Medium/Low)
               ✓ Business impact assessment completed
               ✓ Service dependencies mapped
               ✓ Recovery time objectives (RTO) specified
               ✓ Recovery point objectives (RPO) specified
               ✓ Service availability targets defined
            
            5. **Change Management Validation:**
               ✓ Change classification criteria defined
               ✓ Change approval workflow established
               ✓ Change Advisory Board (CAB) process integration
               ✓ Emergency change procedures documented
               ✓ Change rollback procedures specified
               ✓ Change testing and validation criteria
               ✓ Change communication plan defined
            
            6. **Incident Management Validation:**
               ✓ Incident priority matrix defined (P1/P2/P3/P4)
               ✓ Escalation procedures documented
               ✓ Communication protocols established
               ✓ Resolution timeframes specified
               ✓ On-call procedures defined
               ✓ Post-incident review process established
            
            7. **Operational Monitoring Validation:**
               ✓ Monitoring strategy defined
               ✓ Alerting thresholds specified
               ✓ Dashboard requirements documented
               ✓ Observability stack integration
               ✓ Performance metrics collection
               ✓ Health check procedures defined
            
            **COMPLIANCE VALIDATION:**
            
            8. **Financial Regulatory Compliance Validation:**
               ✓ Applicable financial regulations identified
               ✓ Data protection requirements addressed
               ✓ Audit trail capabilities confirmed
               ✓ Regulatory reporting capabilities validated
               ✓ Risk management framework integration
               ✓ Third-party risk assessment completed
            
            **VALIDATION SCORING:**
            For each checkpoint, provide:
            - Status: ✓ Compliant / ⚠ Partial / ✗ Non-compliant / ? Not addressed
            - Evidence: Reference to specific document sections
            - Gap description: Specific missing elements
            - Remediation actions: Required steps to achieve compliance
            - Priority: High/Medium/Low based on risk and impact
            
            Reference available guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide a comprehensive validation scorecard with specific actionable recommendations.
            """,
            agent=agent,
            context=context_tasks or [],
            expected_output="Architecture validation scorecard with checkpoint status, gap analysis, and specific remediation actions"
        )
    
    def create_final_report_task(self, document_path: str, agent, context_tasks: List[Task]) -> Task:
        """Create a task for generating the final comprehensive review report with explicit validation checkpoints."""
        return Task(
            description=f"""
            As the Senior Technical Architect & Process Compliance Lead, synthesize all review findings and
            validation results to generate the comprehensive architecture review report for: {document_path}
            
            **INTEGRATION OF VALIDATION RESULTS:**
            Integrate findings from the architecture validation scorecard and all specialized reviews.
            
            **EXPLICIT VALIDATION CHECKPOINT REPORTING:**
            
            1. **Executive Summary with Validation Status:**
               - Overall architecture readiness score
               - Enterprise Process Compliance score (% of checkpoints passed)
               - ITSM operational readiness score
               - Financial regulatory compliance score
               - Critical gaps requiring immediate attention
               - Go/No-Go recommendation with justification
            
            2. **Validation Scorecard Summary:**
               - **Architecture Change Process Validation:**
                 * Process adherence score: ✓/⚠/✗ for each checkpoint
                 * Documentation completeness score
                 * Governance validation score
               - **ITSM Operational Validation:**
                 * Service criticality validation score
                 * Change management readiness score
                 * Incident management readiness score
                 * Operational monitoring readiness score
               - **Regulatory Compliance Validation:**
                 * Financial regulatory compliance score
                 * Data protection compliance score
                 * Audit trail completeness score
            
            3. **Product-Centric & Platform Engineering Assessment:**
               - Product value delivery validation
               - Developer experience maturity assessment
               - Platform engineering readiness score
               - Cross-functional team enablement evaluation
               - Technical debt impact assessment
            
            4. **Critical Gap Analysis:**
               - **High Priority Gaps:**
                 * Enterprise process non-compliance issues
                 * Critical ITSM operational gaps
                 * Financial regulatory compliance violations
                 * Security vulnerabilities requiring immediate action
               - **Medium Priority Gaps:**
                 * Operational efficiency improvements
                 * Platform engineering enhancement opportunities
                 * Performance optimization requirements
               - **Low Priority Gaps:**
                 * Future enhancement considerations
                 * Nice-to-have improvements
            
            5. **Risk-Based Remediation Roadmap:**
               - **Immediate Actions (0-30 days):**
                 * Critical compliance gaps
                 * High-priority security issues
                 * Essential operational procedures
               - **Short-term Actions (1-3 months):**
                 * Enterprise process alignment
                 * ITSM procedure implementation
                 * Monitoring and alerting setup
               - **Medium-term Actions (3-6 months):**
                 * Platform engineering improvements
                 * Performance optimization
                 * Integration enhancements
               - **Long-term Actions (6+ months):**
                 * Strategic platform evolution
                 * Technology modernization
                 * Capability enhancement
            
            6. **Validation-Based Recommendations:**
               - **Compliance Recommendations:**
                 * Specific actions to address Enterprise process gaps
                 * Financial regulatory compliance improvements
                 * Documentation and governance enhancements
               - **Operational Recommendations:**
                 * ITSM procedure implementations
                 * Service criticality classification actions
                 * Change management process improvements
               - **Technical Recommendations:**
                 * Architecture pattern improvements
                 * Platform engineering implementations
                 * Security enhancement actions
            
            7. **Architecture Approval Criteria:**
               - **Minimum Approval Requirements:**
                 * Enterprise Process Compliance ≥ 85%
                 * Critical financial regulatory compliance = 100%
                 * High-priority ITSM procedures = 100%
                 * Critical security requirements = 100%
               - **Conditional Approval Criteria:**
                 * Acceptable risk mitigation plans for gaps
                 * Clear remediation timeline (≤ 3 months)
                 * Assigned ownership for gap closure
               - **Approval Recommendations:**
                 * Approve / Conditional Approve / Reject
                 * Specific conditions for conditional approval
                 * Required re-review checkpoints
            
            8. **Implementation Governance:**
               - **Enterprise Process Integration:**
                 * Required approval workflows
                 * Governance checkpoint schedule
                 * Review board presentations required
               - **Progress Monitoring:**
                 * Key performance indicators (KPIs)
                 * Milestone checkpoints
                 * Success criteria validation
               - **Change Control:**
                 * Change management integration
                 * Version control requirements
                 * Configuration management procedures
            
            **FINAL VALIDATION CONFIRMATION:**
            Confirm that your report includes:
            ✓ Explicit validation scores for all checkpoints
            ✓ Clear go/no-go recommendation with justification
            ✓ Risk-based prioritization of all gaps
            ✓ Specific remediation actions with timelines
            ✓ Approval criteria assessment
            ✓ Enterprise process integration roadmap
            ✓ ITSM operational readiness confirmation
            ✓ Financial regulatory compliance validation
            
            Reference guidelines: {list(self.guidelines.keys()) if self.guidelines else 'No guidelines loaded'}
            
            Provide the definitive architecture review report with explicit validation results and clear approval recommendation.
            """,
            agent=agent,
            context=context_tasks,
            expected_output="Comprehensive architecture review report with explicit validation checkpoints, gap analysis, remediation roadmap, and clear approval recommendation"
        )


class ArchitectureReviewCrew:
    """Main crew class for orchestrating architecture document reviews."""
    
    def __init__(self, llm_provider: str = None, guidelines_path: str = None, 
                 gartner_reference_path: str = None, tech_components_path: str = None):
        
        # Set default paths from environment if not provided
        self.guidelines_path = guidelines_path or os.getenv('GUIDELINES_PATH', './data/guidelines/')
        self.gartner_reference_path = gartner_reference_path or os.getenv('GARTNER_REFERENCE_PATH', './data/gartner_reference/')
        self.tech_components_path = tech_components_path or os.getenv('TECH_COMPONENTS_PATH', './data/tech_components/')
        
        # Initialize agents and tasks
        self.agents = ArchitectureReviewAgents(llm_provider)
        self.tasks = ArchitectureReviewTasks(
            self.guidelines_path, 
            self.gartner_reference_path, 
            self.tech_components_path
        )
    
    def create_comprehensive_review_crew(self, document_path: str) -> Crew:
        """Create a crew for comprehensive architecture review."""
        
        # Create agents
        agents_dict = self.agents.get_all_agents()
        
        # Create tasks with proper dependencies
        doc_analysis_task = self.tasks.create_document_analysis_task(
            document_path, 
            agents_dict['technical_architect']
        )
        
        security_task = self.tasks.create_security_review_task(
            document_path, 
            agents_dict['security_architect'],
            [doc_analysis_task]
        )
        
        technical_task = self.tasks.create_technical_review_task(
            document_path, 
            agents_dict['technical_architect'],
            [doc_analysis_task]
        )
        
        performance_task = self.tasks.create_performance_review_task(
            document_path, 
            agents_dict['performance_architect'],
            [doc_analysis_task, technical_task]
        )
        
        integration_task = self.tasks.create_integration_review_task(
            document_path, 
            agents_dict['integration_architect'],
            [doc_analysis_task, technical_task]
        )
        
        compliance_task = self.tasks.create_compliance_review_task(
            document_path,
            agents_dict['compliance_architect'],
            [doc_analysis_task, security_task]
        )
        
        itsm_task = self.tasks.create_itsm_review_task(
            document_path,
            agents_dict['itsm_expert'],
            [doc_analysis_task, technical_task]
        )
        
        # Add architecture validation task before final report
        validation_task = self.tasks.create_architecture_validation_task(
            document_path,
            agents_dict['technical_architect'],
            [doc_analysis_task, security_task, technical_task, performance_task, integration_task, compliance_task, itsm_task]
        )
        
        final_report_task = self.tasks.create_final_report_task(
            document_path,
            agents_dict['technical_architect'],
            [doc_analysis_task, security_task, technical_task, performance_task, integration_task, compliance_task, itsm_task, validation_task]
        )
        
        # Create and configure the crew
        crew = Crew(
            agents=list(agents_dict.values()),
            tasks=[
                doc_analysis_task,
                security_task,
                technical_task,
                performance_task,
                integration_task,
                compliance_task,
                itsm_task,
                validation_task,
                final_report_task
            ],
            process=Process.sequential,
            verbose=True,
            memory=True
        )
        
        return crew
    
    def review_document(self, document_path: str) -> Dict[str, Any]:
        """
        Conduct a comprehensive review of an architecture document.
        
        Args:
            document_path: Path to the architecture document to review
            
        Returns:
            Dict containing the review results
        """
        try:
            crew = self.create_comprehensive_review_crew(document_path)
            result = crew.kickoff()
            
            return {
                'success': True,
                'document_path': document_path,
                'review_result': result,
                'error': None
            }
            
        except Exception as e:
            return {
                'success': False,
                'document_path': document_path,
                'review_result': None,
                'error': str(e)
            }