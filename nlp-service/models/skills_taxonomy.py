"""
ATS Resume Scorer - Skills Taxonomy
Comprehensive categorized skills database with alias mappings for intelligent matching.
"""

# ─────────────────────────────────────────────────
# CATEGORIZED SKILLS DATABASE (500+ skills)
# ─────────────────────────────────────────────────

SKILLS_DATABASE = {
    "programming_languages": [
        "python", "javascript", "typescript", "java", "c++", "c#", "c",
        "go", "golang", "rust", "ruby", "php", "swift", "kotlin", "scala",
        "r", "matlab", "perl", "lua", "haskell", "clojure", "elixir",
        "dart", "objective-c", "assembly", "fortran", "cobol", "groovy",
        "visual basic", "vb.net", "f#", "julia", "solidity", "zig",
    ],

    "frontend": [
        "react", "react.js", "reactjs", "angular", "vue", "vue.js", "vuejs",
        "next.js", "nextjs", "nuxt.js", "nuxtjs", "svelte", "sveltekit",
        "html", "html5", "css", "css3", "sass", "scss", "less",
        "tailwindcss", "tailwind", "bootstrap", "material ui", "mui",
        "chakra ui", "ant design", "styled-components", "emotion",
        "jquery", "webpack", "vite", "parcel", "rollup", "babel",
        "redux", "zustand", "mobx", "recoil", "context api",
        "gatsby", "remix", "astro", "htmx", "alpine.js",
        "storybook", "figma", "sketch", "adobe xd", "webflow",
        "responsive design", "web accessibility", "wcag", "pwa",
    ],

    "backend": [
        "node.js", "nodejs", "express", "express.js", "expressjs",
        "django", "flask", "fastapi", "spring", "spring boot",
        "ruby on rails", "rails", "laravel", "symfony",
        "asp.net", ".net", ".net core", "nestjs", "nest.js",
        "gin", "echo", "fiber", "actix", "rocket",
        "graphql", "rest", "restful", "rest api", "grpc",
        "microservices", "serverless", "websocket", "socket.io",
        "oauth", "jwt", "authentication", "authorization",
        "api design", "api gateway", "swagger", "openapi",
    ],

    "databases": [
        "mongodb", "mongoose", "postgresql", "postgres", "mysql",
        "mariadb", "sqlite", "oracle", "sql server", "mssql",
        "redis", "memcached", "elasticsearch", "opensearch",
        "cassandra", "dynamodb", "couchdb", "couchbase",
        "neo4j", "arangodb", "influxdb", "timescaledb",
        "firebase", "firestore", "supabase", "prisma",
        "sequelize", "typeorm", "knex", "drizzle",
        "sql", "nosql", "plsql", "t-sql",
        "database design", "data modeling", "indexing",
        "replication", "sharding", "partitioning",
    ],

    "cloud_devops": [
        "aws", "amazon web services", "ec2", "s3", "lambda",
        "rds", "dynamodb", "cloudfront", "route 53", "ecs", "eks",
        "gcp", "google cloud", "cloud run", "cloud functions",
        "bigquery", "cloud storage", "gke", "pub/sub",
        "azure", "azure devops", "azure functions", "cosmos db",
        "docker", "kubernetes", "k8s", "helm", "istio",
        "terraform", "ansible", "puppet", "chef", "pulumi",
        "jenkins", "github actions", "gitlab ci", "circleci",
        "travis ci", "bitbucket pipelines", "argo cd",
        "ci/cd", "continuous integration", "continuous deployment",
        "nginx", "apache", "caddy", "traefik",
        "linux", "ubuntu", "centos", "debian", "rhel",
        "bash", "shell scripting", "powershell",
        "monitoring", "prometheus", "grafana", "datadog",
        "new relic", "splunk", "elk stack", "logstash", "kibana",
        "cloudflare", "vercel", "netlify", "heroku", "digitalocean",
        "vagrant", "packer",
    ],

    "data_science_ml": [
        "machine learning", "deep learning", "artificial intelligence",
        "neural networks", "natural language processing", "nlp",
        "computer vision", "reinforcement learning",
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn",
        "pandas", "numpy", "scipy", "matplotlib", "seaborn",
        "plotly", "bokeh", "d3.js", "tableau", "power bi",
        "jupyter", "jupyter notebook", "google colab",
        "feature engineering", "model training", "model deployment",
        "mlops", "mlflow", "kubeflow", "sagemaker", "vertex ai",
        "hugging face", "transformers", "bert", "gpt",
        "llm", "large language models", "langchain", "rag",
        "opencv", "yolo", "object detection", "image classification",
        "time series", "forecasting", "anomaly detection",
        "regression", "classification", "clustering", "pca",
        "random forest", "gradient boosting", "xgboost", "lightgbm",
        "data analysis", "data visualization", "data mining",
        "data engineering", "etl", "data pipeline",
        "spark", "apache spark", "hadoop", "hive", "kafka",
        "airflow", "dbt", "snowflake", "databricks", "redshift",
        "statistics", "a/b testing", "hypothesis testing",
        "bayesian", "monte carlo",
    ],

    "mobile": [
        "react native", "flutter", "ionic", "xamarin",
        "android", "android studio", "kotlin multiplatform",
        "ios", "xcode", "swiftui", "uikit", "cocoapods",
        "expo", "capacitor", "cordova",
        "mobile development", "responsive design",
        "app store", "play store", "testflight",
        "push notifications", "deep linking",
    ],

    "testing_qa": [
        "unit testing", "integration testing", "e2e testing",
        "jest", "mocha", "chai", "jasmine", "karma",
        "pytest", "unittest", "nose",
        "selenium", "cypress", "playwright", "puppeteer",
        "postman", "insomnia", "rest client",
        "junit", "testng", "mockito",
        "testing library", "react testing library", "enzyme",
        "tdd", "bdd", "test-driven development",
        "code coverage", "mutation testing",
        "load testing", "performance testing", "jmeter",
        "qa automation", "quality assurance",
    ],

    "security": [
        "cybersecurity", "information security", "network security",
        "penetration testing", "ethical hacking", "vulnerability assessment",
        "owasp", "xss", "csrf", "sql injection",
        "encryption", "ssl/tls", "https", "certificates",
        "firewalls", "ids/ips", "siem", "soc",
        "identity management", "iam", "sso", "saml",
        "security audit", "compliance", "gdpr", "hipaa", "pci-dss",
        "zero trust", "devsecops", "secret management",
    ],

    "project_management": [
        "agile", "scrum", "kanban", "waterfall", "lean",
        "jira", "trello", "asana", "monday.com", "notion",
        "confluence", "slack", "microsoft teams",
        "project management", "product management",
        "sprint planning", "backlog grooming", "retrospective",
        "stakeholder management", "risk management",
        "roadmap", "okrs", "kpis",
    ],

    "soft_skills": [
        "leadership", "communication", "teamwork", "collaboration",
        "problem-solving", "critical thinking", "analytical thinking",
        "time management", "adaptability", "creativity",
        "presentation skills", "public speaking", "mentoring",
        "negotiation", "conflict resolution", "decision making",
        "attention to detail", "self-motivated", "work ethic",
        "cross-functional", "remote work", "async communication",
    ],

    "design": [
        "ui design", "ux design", "ui/ux", "user research",
        "wireframing", "prototyping", "user testing",
        "figma", "sketch", "adobe xd", "invision",
        "photoshop", "illustrator", "after effects",
        "design systems", "component libraries",
        "information architecture", "interaction design",
        "visual design", "typography", "color theory",
    ],

    "blockchain_web3": [
        "blockchain", "ethereum", "solidity", "smart contracts",
        "web3", "web3.js", "ethers.js", "hardhat", "truffle",
        "defi", "nft", "dao", "dapp",
        "consensus algorithms", "cryptography",
        "bitcoin", "polygon", "solana", "avalanche",
        "ipfs", "the graph", "chainlink",
    ],

    "version_control": [
        "git", "github", "gitlab", "bitbucket",
        "version control", "branching strategy", "gitflow",
        "code review", "pull requests", "merge conflicts",
        "svn", "mercurial",
    ],
}


# ─────────────────────────────────────────────────
# ALIAS MAPPING (abbreviation → canonical name)
# ─────────────────────────────────────────────────

SKILL_ALIASES = {
    # Programming languages
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "cpp": "c++",
    "csharp": "c#",
    "golang": "go",
    "rb": "ruby",
    "obj-c": "objective-c",
    "objc": "objective-c",
    "vb": "visual basic",

    # Frontend
    "reactjs": "react",
    "react.js": "react",
    "vuejs": "vue",
    "vue.js": "vue",
    "nextjs": "next.js",
    "nuxtjs": "nuxt.js",
    "angularjs": "angular",
    "angular.js": "angular",
    "tailwind": "tailwindcss",
    "tw": "tailwindcss",
    "bs": "bootstrap",
    "mui": "material ui",

    # Backend
    "nodejs": "node.js",
    "node": "node.js",
    "expressjs": "express",
    "express.js": "express",
    "nestjs": "nest.js",
    "drf": "django",
    "django rest framework": "django",
    "spring mvc": "spring",
    "dotnet": ".net",
    "dot net": ".net",

    # Databases
    "postgres": "postgresql",
    "pg": "postgresql",
    "mongo": "mongodb",
    "ms sql": "sql server",
    "mssql": "sql server",
    "elastic": "elasticsearch",
    "es": "elasticsearch",
    "ddb": "dynamodb",

    # Cloud
    "amazon web services": "aws",
    "google cloud": "gcp",
    "google cloud platform": "gcp",
    "k8s": "kubernetes",
    "k8": "kubernetes",
    "gh actions": "github actions",

    # Data Science / ML
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "cv": "computer vision",
    "rl": "reinforcement learning",
    "nlp": "natural language processing",
    "tf": "tensorflow",
    "sklearn": "scikit-learn",
    "sk-learn": "scikit-learn",
    "np": "numpy",
    "pd": "pandas",
    "plt": "matplotlib",
    "sns": "seaborn",
    "llms": "large language models",
    "llm": "large language models",

    # Mobile
    "rn": "react native",
    "rn expo": "react native",

    # Testing
    "tdd": "test-driven development",
    "bdd": "behavior-driven development",
    "rtl": "react testing library",

    # Version control
    "gh": "github",
    "gl": "gitlab",
    "bb": "bitbucket",
    "vcs": "version control",

    # DevOps
    "ci/cd": "continuous integration",
    "cicd": "continuous integration",

    # Security
    "infosec": "information security",
    "appsec": "application security",
    "pentest": "penetration testing",
}


# ─────────────────────────────────────────────────
# EDUCATION PATTERNS
# ─────────────────────────────────────────────────

DEGREE_PATTERNS = [
    # Doctorates
    (r'\b(?:ph\.?d\.?|doctorate|doctor of philosophy)\b', 'phd'),
    # Masters
    (r'\b(?:m\.?s\.?c?\.?|m\.?tech\.?|m\.?a\.?|m\.?b\.?a\.?|master(?:s|\'s)?)\b', 'masters'),
    (r'\b(?:mba)\b', 'mba'),
    # Bachelors
    (r'\b(?:b\.?s\.?c?\.?|b\.?tech\.?|b\.?a\.?|b\.?e\.?|bachelor(?:s|\'s)?)\b', 'bachelors'),
    (r'\b(?:b\.?tech)\b', 'b.tech'),
    # Associates
    (r'\b(?:associate(?:s|\'s)?)\b', 'associate'),
    # Diplomas
    (r'\b(?:diploma|certificate|certification)\b', 'diploma'),
    # High school
    (r'\b(?:high school|secondary|hsc|ssc|12th|10th)\b', 'high school'),
]


# ─────────────────────────────────────────────────
# CERTIFICATION PATTERNS
# ─────────────────────────────────────────────────

CERTIFICATION_PATTERNS = [
    r'aws\s+certified\s+[\w\s-]+(?:architect|developer|engineer|administrator|practitioner)',
    r'google\s+cloud\s+(?:professional\s+)?(?:architect|engineer|developer)',
    r'azure\s+(?:administrator|developer|architect|engineer|fundamentals)',
    r'certified\s+kubernetes\s+(?:administrator|developer|security)',
    r'cka|ckad|cks',
    r'pmp|project management professional',
    r'csm|certified scrum master',
    r'cissp|cism|ceh|comptia\s+security\+',
    r'comptia\s+(?:a\+|network\+|security\+|cloud\+|linux\+)',
    r'ccna|ccnp|ccie',
    r'oracle\s+certified\s+[\w\s]+',
    r'salesforce\s+(?:administrator|developer|architect|consultant)',
    r'istqb|certified\s+tester',
    r'togaf',
    r'itil',
    r'six sigma\s+(?:green|black|yellow)\s+belt',
]


# ─────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────

def get_all_skills_flat():
    """Return a flat set of all skills from all categories."""
    skills = set()
    for category_skills in SKILLS_DATABASE.values():
        skills.update(category_skills)
    return skills


def resolve_alias(skill_name):
    """
    Resolve a skill alias to its canonical name.

    Args:
        skill_name (str): Skill name or alias

    Returns:
        str: Canonical skill name
    """
    normalized = skill_name.lower().strip()
    return SKILL_ALIASES.get(normalized, normalized)


def get_skill_category(skill_name):
    """
    Find the category a skill belongs to.

    Args:
        skill_name (str): Skill name

    Returns:
        str or None: Category name, or None if not found
    """
    normalized = resolve_alias(skill_name)
    for category, skills in SKILLS_DATABASE.items():
        if normalized in skills:
            return category
    return None


def get_skills_by_category(category):
    """
    Get all skills in a specific category.

    Args:
        category (str): Category name

    Returns:
        list: List of skills in that category
    """
    return SKILLS_DATABASE.get(category, [])
