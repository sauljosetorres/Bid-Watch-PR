# Enhanced keyword detection for BidWatch Analyzer
# Updated with infrastructure technology keywords

def get_enhanced_keywords():
    """Enhanced keyword detection including infrastructure technology terms"""
    
    # Strong technology indicators (existing + new)
    strong_tech_keywords = [
        # Existing keywords
        'electronic', 'sistema', 'software', 'tecnolog', 'informatic', 'datos',
        'digital', 'computer', 'servidor', 'network', 'database', 'cloud',
        'aplicacion', 'plataforma', 'web', 'internet', 'security', 'seguridad',
        'cybernetic', 'cibernetico', 'mainframe', 'server', 'infrastructure',
        'infraestructura', 'modernization', 'modernizacion', 'automation',
        'automatizacion', 'integration', 'integracion', 'development',
        'desarrollo', 'programming', 'programacion', 'analytics', 'analitica',
        
        # NEW: Infrastructure technology keywords
        'infraestructura tecnologica', 'servidores', 'equipo de redes', 'networking',
        'switches', 'routers', 'firewall', 'wifi', 'wireless', 'ethernet',
        'datacenter', 'centro de datos', 'storage', 'almacenamiento',
        'virtualization', 'virtualizacion', 'backup', 'respaldo'
    ]
    
    # Emerging technology keywords (expanded)
    emerging_tech_keywords = [
        'iot', 'internet of things', 'sensores', 'artificial intelligence', 'ai',
        'machine learning', 'blockchain', 'smart city', 'ciudad inteligente',
        'mobile app', 'aplicacion movil', 'api', 'microservices', 'containers',
        'kubernetes', 'serverless', 'edge computing', 'real-time', 'tiempo real',
        
        # NEW: Network infrastructure specific
        'load balancer', 'balanceador', 'vpn', 'wan', 'lan', 'fiber optic',
        'fibra optica', 'bandwidth', 'ancho de banda', 'latency', 'latencia'
    ]
    
    # Government/Public sector specific
    government_keywords = [
        'citizen portal', 'portal ciudadano', 'e-government', 'gobierno electronico',
        'digital transformation', 'transformacion digital', 'transparency',
        'transparencia', 'open data', 'datos abiertos', 'gis', 'mapping',
        'public safety', 'seguridad publica', 'emergency response', 'respuesta emergencia'
    ]
    
    return {
        'strong_tech': strong_tech_keywords,
        'emerging_tech': emerging_tech_keywords,
        'government': government_keywords
    }

# Updated scoring criteria with infrastructure focus
ENHANCED_SCORING_CRITERIA = {
    "infrastructure_modernization": {
        "weight": 0.35,  # Higher weight for infrastructure
        "indicators": [
            "server replacement", "network upgrade", "datacenter modernization",
            "cloud migration", "infrastructure consolidation"
        ]
    },
    "aws_service_alignment": {
        "weight": 0.30,
        "services": [
            "Amazon EC2", "AWS Direct Connect", "Amazon VPC", "AWS Transit Gateway",
            "AWS Storage Gateway", "Amazon EBS", "AWS Backup", "AWS Systems Manager"
        ]
    },
    "business_impact": {
        "weight": 0.20,
        "factors": ["operational_efficiency", "cost_reduction", "scalability"]
    },
    "implementation_urgency": {
        "weight": 0.15,
        "factors": ["deadline_proximity", "system_criticality", "compliance_requirements"]
    }
}
