from kb_core import M, Role

GH = "GitHub: Get started @ https://docs.github.com/en/get-started"
PYDOC = "Python official tutorial @ https://docs.python.org/3/tutorial/"
GITDOC = "Git documentation @ https://git-scm.com/doc"
CF = "Cloudflare Learning Center @ https://www.cloudflare.com/learning/"
HUB = "HubSpot Academy @ https://academy.hubspot.com/"
SKILL = "Google Skillshop @ https://skillshop.withgoogle.com/"
NNG = "Nielsen Norman Group articles @ https://www.nngroup.com/articles/"
IDF = "Interaction Design Foundation @ https://www.interaction-design.org/literature"
FIGMA = "Figma Help Center @ https://help.figma.com/hc/en-us"
M3 = "Material Design 3 @ https://m3.material.io/"
OWASP = "OWASP Top Ten @ https://owasp.org/www-project-top-ten/"
THM = "TryHackMe @ https://tryhackme.com/"
LINJ = "Linux Journey @ https://linuxjourney.com/"

devops = Role(
    id="devops", title="DevOps Engineer",
    aliases=["DevOps engineer", "devops engineer", "cloud and devops engineer"],
    intro="You help teams build, test and run software smoothly and safely.",
    prereqs=[("Basic computer skills", "Use files, folders and a terminal window a little."),
             ("Basic logic", "Think step by step, like following a recipe."),
             ("Simple English reading", "Most documentation is in English.")],
    phases=[
        ("Foundations", "Learn the systems every DevOps engineer works on.", [
            M("linux", "Linux and the Command Line",
              "Most servers run Linux, so you must be comfortable in the terminal.", 35, 0,
              "Files, folders and permissions = move around and control access | "
              "Essential commands = ls, cd, grep, cat and more | "
              "Processes and services = see and control running programs | "
              "Package managers = install software safely | "
              "Users and SSH = log in to remote machines",
              [LINJ], "linux command line full course for beginners",
              "Set up a Linux virtual machine and complete 30 command-line tasks.",
              tags=("linux",)),
            M("net", "Networking Basics",
              "Servers talk through networks, and many problems come from the network.", 25, 0,
              "IP addresses and DNS = how computers find each other | "
              "TCP, UDP and ports = how data travels | "
              "HTTP and HTTPS = how websites talk | "
              "Firewalls = rules that allow or block traffic | "
              "Load balancers = share traffic between servers",
              [CF], "computer networking basics for beginners",
              "Draw how a web request travels from your laptop to a website.",
              tags=("networking",)),
            M("git", "Git and Collaboration",
              "Git is how teams share and review code and configuration.", 12, 0,
              "Repository and commits = save work history | "
              "Branches and merging = work in parallel | "
              "Pull requests = review before changes go live | "
              "Fixing merge conflicts = combine different changes | "
              "Good commit habits = clear messages and small changes",
              [GITDOC, GH], "git and github for beginners",
              "Make a pull request on your own practice repository.",
              tags=("git",)),
            M("script", "Bash and Python Scripting",
              "Scripts save hours by doing repeated work for you.", 30, 1,
              "Shell scripts = save commands in a file | "
              "Variables, loops and conditions = add logic | "
              "Working with files and text = search and change data | "
              "Python for automation = larger tasks with libraries | "
              "Cron jobs = run tasks on a schedule",
              ["Bash reference manual @ https://www.gnu.org/software/bash/manual/", PYDOC],
              "bash scripting for beginners",
              "Write a script that backs up a folder every night.",
              tags=("scripting", "python"), requires=("linux",)),
        ]),
        ("Build and Ship", "Learn to package software and deliver it automatically.", [
            M("docker", "Containers with Docker",
              "Containers make apps run the same on every machine.", 35, 1,
              "Images and containers = packaged apps | "
              "Dockerfile = the recipe for an image | "
              "Volumes and networks = keep data and connect containers | "
              "Docker Compose = run several containers together | "
              "Image safety and size = keep images small and clean",
              ["Docker: Get started @ https://docs.docker.com/get-started/"],
              "docker tutorial for beginners",
              "Containerize a small web app with a database.",
              tags=("docker",), requires=("linux",)),
            M("ci", "CI/CD with GitHub Actions",
              "Automatic builds and tests catch mistakes early and save time.", 30, 1,
              "CI/CD idea = build, test and release automatically | "
              "Workflows and triggers = when your pipeline runs | "
              "Build and test jobs = check every change | "
              "Secrets = keep passwords out of code | "
              "Automatic deployment = ship after tests pass",
              ["GitHub Actions docs @ https://docs.github.com/en/actions"],
              "github actions ci cd tutorial",
              "Build a pipeline that tests and builds your Docker image.",
              requires=("git", "docker")),
            M("cloud", "Cloud Basics (AWS)",
              "Most companies run their software in the cloud.", 40, 1,
              "Cloud ideas = regions, accounts and IAM | "
              "Virtual machines (EC2) = rent a server | "
              "Storage (S3) = store files safely | "
              "Networking (VPC) = private networks in the cloud | "
              "Cost control = avoid surprise bills",
              ["AWS: Getting started @ https://aws.amazon.com/getting-started/"],
              "aws cloud basics for beginners",
              "Host a small website on AWS and set a billing alert.",
              tags=("cloud",), requires=("net",)),
        ]),
        ("Scale and Operate", "Learn to run many services reliably.", [
            M("k8s", "Kubernetes",
              "Kubernetes runs many containers at large scale.", 50, 2,
              "Pods and deployments = run and manage containers | "
              "Services and networking = connect apps | "
              "Config and secrets = manage settings safely | "
              "Scaling and updates = grow and change without downtime | "
              "Helm basics = install apps with ready templates",
              ["Kubernetes tutorials @ https://kubernetes.io/docs/tutorials/"],
              "kubernetes tutorial for beginners",
              "Deploy a two-service app on a local Kubernetes cluster.",
              requires=("docker",)),
            M("iac", "Infrastructure as Code",
              "Writing infrastructure as code makes it repeatable and reviewable.", 40, 2,
              "Infrastructure as code idea = create servers with files | "
              "Terraform resources and state = how Terraform tracks changes | "
              "Variables and modules = reuse your code | "
              "Ansible playbooks = set up servers automatically | "
              "Safe changes = plan, review and apply",
              ["Terraform tutorials @ https://developer.hashicorp.com/terraform/tutorials",
               "Ansible documentation @ https://docs.ansible.com/"],
              "terraform tutorial for beginners aws",
              "Create a small cloud network and server using Terraform only.",
              requires=("cloud",)),
            M("mon", "Monitoring and Logging",
              "You must see problems before your users do.", 30, 2,
              "Metrics, logs and traces = three ways to see a system | "
              "Prometheus basics = collect numbers over time | "
              "Grafana dashboards = see system health | "
              "Alerts = get notified of real problems | "
              "Incident habits = stay calm and write what you learned",
              ["Prometheus overview @ https://prometheus.io/docs/introduction/overview/",
               "Grafana documentation @ https://grafana.com/docs/grafana/latest/"],
              "prometheus grafana tutorial for beginners",
              "Add a dashboard and one alert to a running app.",
              requires=("docker",)),
            M("capstone", "Portfolio Projects and Job Preparation",
              "A full pipeline project proves you can run real systems.", 45, 2,
              "Plan one end-to-end project = code to running cloud app | "
              "Automate the whole pipeline = CI/CD and infrastructure code | "
              "Add monitoring = dashboards and alerts | "
              "Write clear documentation = diagram and README | "
              "Interview practice = Linux, Docker, cloud and CI questions",
              [GH, "AWS: Getting started @ https://aws.amazon.com/getting-started/"],
              "devops portfolio project ideas",
              "Publish one automated project with a diagram and a README.",
              project=True),
        ]),
    ],
    final="Finish with one fully automated project, then start applying and practicing interviews.",
)

marketing = Role(
    id="digital_marketing", title="Digital Marketing Specialist",
    aliases=["digital marketer", "digital marketing specialist", "online marketing specialist"],
    intro="You help businesses find customers and grow using the internet.",
    prereqs=[("Basic computer skills", "Use a browser, documents and email comfortably."),
             ("Clear writing", "Write simple, correct sentences in English."),
             ("Curiosity about people", "Notice why people buy or ignore things.")],
    phases=[
        ("Marketing Foundations", "Learn how marketing works before using tools.", [
            M("basics", "Marketing Basics and Customer Research",
              "Good marketing starts with knowing the customer.", 25, 0,
              "Marketing funnel = from awareness to purchase | "
              "Target customers = describe who you want to reach | "
              "Customer research = learn what people need | "
              "Brand voice = how your business sounds | "
              "Goals and budget = decide what success means",
              [HUB], "digital marketing basics for beginners",
              "Describe one customer group for a small business and list their 5 main needs.",
              tags=("research",)),
            M("content", "Content Writing and Copywriting",
              "Words are the main tool of digital marketing.", 30, 0,
              "Headlines and hooks = get people to read | "
              "Writing for the web = short, clear and easy to scan | "
              "Copywriting basics = ask people to take action | "
              "Editing = remove extra words | "
              "Content calendar = plan what to post and when",
              [HUB, "Google Search Central: Helpful content @ https://developers.google.com/search/docs/fundamentals/creating-helpful-content"],
              "content writing and copywriting for beginners",
              "Write 3 blog post outlines and 5 ad headlines for one product.",
              tags=("writing",)),
            M("canva", "Design Basics with Canva",
              "Simple, clean visuals make your posts and ads work better.", 15, 0,
              "Layout and spacing = keep designs clean | "
              "Colors and fonts = choose a clear look | "
              "Social posts and banners = common marketing sizes | "
              "Brand kit = save colors, logo and fonts | "
              "Exporting = save the right file for each platform",
              ["Canva Design School @ https://www.canva.com/designschool/"],
              "canva tutorial for beginners marketing",
              "Design 5 matching social posts for one brand.",
              tags=("canva",), optional=True),
        ]),
        ("Marketing Channels", "Learn the main ways to reach customers online.", [
            M("seo", "SEO (Search Engine Optimization)",
              "SEO brings free visitors from search engines.", 45, 1,
              "How search engines work = crawling, indexing and ranking | "
              "Keyword research = find what people search for | "
              "On-page SEO = titles, headings and content | "
              "Backlinks = other sites linking to yours | "
              "Google Search Console = check your site's search health",
              ["Google SEO starter guide @ https://developers.google.com/search/docs/fundamentals/seo-starter-guide",
               "Moz: Beginner's Guide to SEO @ https://moz.com/beginners-guide-to-seo"],
              "seo tutorial for beginners",
              "Improve one page of a small website and note the changes.",
              tags=("seo",), requires=("content",)),
            M("social", "Social Media Marketing",
              "Social media helps brands talk to people every day.", 35, 1,
              "Choosing platforms = go where your customers are | "
              "Content types = posts, reels and stories | "
              "Posting schedule = stay consistent | "
              "Community care = reply and build trust | "
              "Measuring results = reach, clicks and saves",
              [HUB], "social media marketing for beginners",
              "Run a 2-week posting plan for a small account and record the results.",
              tags=("social",), requires=("basics",)),
            M("email", "Email Marketing",
              "Email gives a direct line to customers who already know you.", 25, 1,
              "Building a list = collect emails with permission | "
              "Writing emails = clear subject and one main action | "
              "Segments = send the right message to the right people | "
              "Automation = welcome and follow-up emails | "
              "Open and click rates = see what works",
              ["Mailchimp resources @ https://mailchimp.com/resources/", HUB],
              "email marketing tutorial for beginners",
              "Write a 4-email welcome series for one business.",
              tags=("email",), requires=("content",)),
            M("ads", "Paid Ads (Google and Meta)",
              "Ads bring fast results when you know how to control the budget.", 40, 1,
              "How ad auctions work = why costs change | "
              "Campaign setup = goals, audience and budget | "
              "Ad copy and images = what people see | "
              "Targeting = choose the right audience | "
              "Testing and improving = keep the best ads",
              ["Google Ads Help @ https://support.google.com/google-ads", SKILL],
              "google ads tutorial for beginners",
              "Plan a small ad campaign with budget, audience and 3 ad versions.",
              requires=("basics",)),
        ]),
        ("Measure and Grow", "Learn to read results and improve them.", [
            M("analytics", "Web Analytics with Google Analytics",
              "Numbers show what works and what wastes money.", 30, 1,
              "Key terms = users, sessions and events | "
              "Setting up tracking = add a tag to a site | "
              "Reading reports = traffic, behavior and sources | "
              "Goals and conversions = count important actions | "
              "Simple reporting = tell what changed and why",
              ["Google Analytics Help @ https://support.google.com/analytics", SKILL],
              "google analytics 4 tutorial for beginners",
              "Read a demo analytics account and write a 1-page report.",
              tags=("analytics",)),
            M("cro", "Conversion and Funnel Optimization",
              "More visitors only help if more of them take action.", 25, 2,
              "Funnels = steps from visit to purchase | "
              "Landing pages = make one clear offer | "
              "A/B testing = compare two versions fairly | "
              "Finding drop-offs = see where people leave | "
              "Prioritizing ideas = pick tests with the best payoff",
              [HUB, SKILL], "conversion rate optimization for beginners",
              "Suggest and plan 3 tests for one landing page.",
              requires=("analytics",)),
            M("strategy", "Marketing Strategy and Reporting",
              "Strategy connects all channels to one business goal.", 25, 2,
              "Setting goals (OKRs) = clear targets | "
              "Choosing channels = use limited time and money well | "
              "Budget planning = decide how to split spending | "
              "Reporting = explain results simply | "
              "Working with a team = share plans and feedback",
              [HUB], "digital marketing strategy for beginners",
              "Write a 90-day marketing plan for a small business.",
              requires=("analytics",)),
            M("capstone", "Portfolio Campaign and Job Preparation",
              "A real campaign with results is stronger than any certificate.", 40, 2,
              "Pick a real or practice brand = a shop, a club or your own idea | "
              "Run a small campaign = content, channels and tracking | "
              "Report the results = numbers, lessons and next steps | "
              "Resume and LinkedIn = show projects and numbers | "
              "Interview practice = strategy and tool questions",
              [SKILL, "Google Search Console Help @ https://support.google.com/webmasters"],
              "digital marketing portfolio project ideas",
              "Finish one campaign case study with numbers.", project=True),
        ]),
    ],
    final="Finish with one campaign case study, then start applying for junior roles or freelance work.",
)

cyber = Role(
    id="cybersecurity", title="Cybersecurity Analyst (SOC)",
    aliases=["cybersecurity analyst", "SOC analyst", "security analyst"],
    intro="You watch for attacks, investigate alerts and help protect an organization.",
    prereqs=[("Basic computer skills", "Use files, folders and a terminal window a little."),
             ("Curiosity and patience", "Investigating problems takes careful steps."),
             ("Simple English reading", "Most security material is in English.")],
    phases=[
        ("IT and Security Foundations", "Learn how computers and networks work before learning defense.", [
            M("net", "Networking Fundamentals",
              "Most attacks travel over networks, so you must read network traffic.", 35, 0,
              "IP addresses and DNS = how computers find each other | "
              "TCP, UDP and ports = how data travels | "
              "HTTP and HTTPS = how websites talk | "
              "Firewalls and VPNs = tools that protect traffic | "
              "Reading packets = see traffic in a tool like Wireshark",
              [CF, "Wireshark documentation @ https://www.wireshark.org/docs/"],
              "networking fundamentals for cybersecurity beginners",
              "Capture your own web traffic and explain 5 packets.",
              tags=("networking",)),
            M("os", "Linux and Windows Basics",
              "Analysts investigate both Linux and Windows machines.", 30, 0,
              "Linux commands = move around and read files | "
              "Users and permissions = who can do what | "
              "Processes and services = what is running | "
              "Windows basics = settings, users and event logs | "
              "Command line habits = work safely and carefully",
              [LINJ, "Microsoft Learn: Training @ https://learn.microsoft.com/en-us/training/"],
              "linux and windows basics for cybersecurity",
              "Set up two virtual machines and complete 25 tasks.",
              tags=("linux",)),
            M("secbasics", "Security Basics: Threats and Risk",
              "You need the common words and ideas of security first.", 25, 0,
              "CIA triad = keep data private, correct and available | "
              "Common threats = phishing, malware and ransomware | "
              "Risk = how likely and how harmful | "
              "Frameworks = NIST Cybersecurity Framework basics | "
              "Good habits = strong passwords and multi-factor login",
              ["NIST Cybersecurity Framework @ https://www.nist.gov/cyberframework",
               "CISA @ https://www.cisa.gov/"],
              "cybersecurity fundamentals for beginners",
              "Explain 5 attacks in simple words to a friend.",
              tags=("security",)),
        ]),
        ("Defense Skills", "Learn how analysts find and handle attacks.", [
            M("crypto", "Cryptography and Access Control Basics",
              "Encryption and login controls protect almost everything online.", 20, 1,
              "Encryption = hide data with a key | "
              "Hashing = fingerprint of data | "
              "HTTPS and certificates = trust on the web | "
              "Authentication = prove who you are | "
              "Least privilege = give only the access needed",
              [CF, OWASP], "cryptography basics for beginners",
              "Explain how HTTPS protects a login page.", requires=("secbasics",)),
            M("logs", "Logs, SIEM and Monitoring",
              "Logs are the main clues when something goes wrong.", 40, 1,
              "Log types = system, network and application logs | "
              "SIEM idea = one place to search all logs | "
              "Searching logs = find signs of attacks | "
              "Alerts = decide which alerts matter | "
              "Dashboards = see the big picture",
              ["Splunk documentation @ https://docs.splunk.com/Documentation",
               "Elastic documentation @ https://www.elastic.co/guide/index.html"],
              "siem and log analysis for beginners",
              "Search sample logs and find 3 suspicious events.",
              requires=("net", "os")),
            M("ir", "Incident Response",
              "When an attack happens, a clear plan reduces the damage.", 35, 1,
              "Incident response steps = prepare, detect, contain, recover | "
              "Triage = decide what to handle first | "
              "Collecting evidence = keep careful notes | "
              "Containment = stop the spread | "
              "Reports = explain what happened and what to fix",
              ["NIST Cybersecurity Framework @ https://www.nist.gov/cyberframework",
               "CISA @ https://www.cisa.gov/"],
              "incident response for beginners",
              "Write an incident report for a practice phishing case.",
              tags=("incident",), requires=("secbasics",)),
            M("vuln", "Vulnerabilities and Web Security",
              "Many attacks use known weaknesses in websites and systems.", 35, 1,
              "Vulnerability scanning = find known weaknesses | "
              "OWASP Top Ten = the most common web risks | "
              "SQL injection and XSS = common web attacks | "
              "Patching = fix weaknesses quickly | "
              "Safe practice labs = learn on legal practice sites",
              [OWASP, THM], "web security basics owasp for beginners",
              "Complete 5 beginner web security labs and write a note on each.",
              requires=("net",)),
        ]),
        ("Advanced and Job-Ready", "Learn how to hunt threats and prove your skills.", [
            M("threat", "Threat Hunting and MITRE ATT&CK",
              "Threat hunters look for attackers before alerts appear.", 35, 2,
              "MITRE ATT&CK = a map of attacker steps | "
              "Threat hunting idea = search with a question | "
              "Indicators = signs of an attack | "
              "Writing detections = turn findings into alerts | "
              "Using threat reports = learn from real cases",
              ["MITRE ATT&CK @ https://attack.mitre.org/"],
              "mitre attack framework for beginners",
              "Pick one attack technique and write how you would detect it.",
              requires=("logs",)),
            M("pysec", "Python for Security Automation",
              "Small scripts save time during investigations.", 30, 2,
              "Python basics = variables, loops and functions | "
              "Reading files and logs = process lots of data | "
              "Using APIs = pull data from security tools | "
              "Simple detection scripts = flag unusual events | "
              "Writing clean scripts = easy for teammates to read",
              [PYDOC], "python for cybersecurity beginners",
              "Write a script that finds failed logins in a log file.",
              tags=("python",), optional=True),
            M("capstone", "Home Lab, Portfolio and Certification Preparation",
              "A home lab and write-ups prove skills and help you prepare for entry-level exams.", 45, 2,
              "Build a home lab = virtual machines for practice | "
              "Write investigation notes = clear steps and findings | "
              "Practice platforms = hands-on challenges | "
              "Entry-level certificate prep = for example CompTIA Security+ | "
              "Interview practice = incidents, networking and logs",
              [THM, "CompTIA Security+ @ https://www.comptia.org/certifications/security"],
              "cybersecurity home lab and portfolio ideas",
              "Publish 3 investigation write-ups from your lab.", project=True),
        ]),
    ],
    final="Finish with three investigation write-ups from your home lab, then apply for junior analyst roles.",
)

ux = Role(
    id="ux_designer", title="UI/UX Designer",
    aliases=["UI/UX designer", "UX designer", "product designer"],
    intro="You design apps and websites that are easy and pleasant to use.",
    prereqs=[("Basic computer skills", "Use a browser and install apps comfortably."),
             ("An eye for detail", "Notice spacing, alignment and clarity."),
             ("Simple English reading", "Most design material is in English.")],
    phases=[
        ("Design Foundations", "Learn how people use things and how good design looks.", [
            M("ux", "UX Basics and Design Thinking",
              "UX is about solving the real problem of real people.", 25, 0,
              "What UX and UI mean = how it works and how it looks | "
              "Design thinking = empathize, define, ideate, prototype, test | "
              "User goals = what people want to do | "
              "Common design problems = confusing menus and too many steps | "
              "Design process in a team = who does what",
              [NNG, IDF], "ux design basics for beginners",
              "Review one app and write 5 problems and 5 ideas.", tags=("research",)),
            M("visual", "Visual Design: Layout, Color and Type",
              "Good visuals guide the eye and make pages easy to read.", 35, 0,
              "Layout and grids = place things in order | "
              "Spacing and alignment = clean and calm pages | "
              "Color and contrast = readable and on brand | "
              "Typography = choose and pair fonts | "
              "Visual hierarchy = show what matters most",
              ["Laws of UX @ https://lawsofux.com/",
               "Google Fonts Knowledge @ https://fonts.google.com/knowledge", M3],
              "ui visual design basics layout color typography",
              "Redesign one poor-looking screen and explain each change.", tags=("design",)),
        ]),
        ("Research and Structure", "Learn to find the problem and organize the solution.", [
            M("research", "User Research",
              "Research stops you from designing for the wrong problem.", 35, 1,
              "Interviews = ask open questions and listen | "
              "Surveys = learn from many people fast | "
              "Personas = describe typical users | "
              "Journey maps = follow a user from start to finish | "
              "Finding patterns = turn notes into insights",
              [NNG, "Usability.gov @ https://www.usability.gov/"],
              "ux research methods for beginners",
              "Interview 3 people and write 5 findings.", requires=("ux",)),
            M("ia", "Information Architecture and User Flows",
              "A clear structure helps users find things without thinking.", 25, 1,
              "Sitemaps = list all pages and groups | "
              "Navigation = menus people understand | "
              "User flows = steps to finish a task | "
              "Labels = use words users know | "
              "Card sorting = let users group content",
              [NNG, IDF], "information architecture and user flows beginners",
              "Draw a sitemap and one user flow for a food-delivery app.", requires=("research",)),
            M("wire", "Wireframing and Prototyping in Figma",
              "Prototypes let you test ideas before building anything.", 45, 1,
              "Figma basics = frames, shapes and text | "
              "Low-fidelity wireframes = quick sketches of screens | "
              "Components = reusable design parts | "
              "Auto layout = designs that resize well | "
              "Clickable prototypes = show how screens connect",
              [FIGMA], "figma tutorial for beginners ui ux",
              "Make a clickable prototype of a 6-screen mobile app.",
              tags=("figma",), requires=("ux",)),
        ]),
        ("Polish and Test", "Learn to improve designs and prove they work.", [
            M("ui", "UI Design Systems and Components",
              "A design system keeps big products consistent.", 40, 1,
              "Style guide = colors, type and spacing rules | "
              "Component library = buttons, forms and cards | "
              "Design tokens = named values for style | "
              "Responsive screens = phone, tablet and desktop | "
              "Platform rules = Material and Apple guidelines",
              [M3, "Apple Human Interface Guidelines @ https://developer.apple.com/design/human-interface-guidelines/", FIGMA],
              "ui design system figma tutorial",
              "Build a small design system with 10 components.", requires=("visual", "wire")),
            M("usability", "Usability Testing",
              "Testing shows what really confuses users.", 25, 2,
              "Test plan = goals, tasks and questions | "
              "Moderated and unmoderated tests = with or without a guide | "
              "Observing without helping = learn from mistakes | "
              "Finding problems = rate how serious each one is | "
              "Reporting = clear fixes for the team",
              ["Usability.gov @ https://www.usability.gov/", NNG],
              "usability testing for beginners",
              "Test your prototype with 5 people and list the top 5 fixes.", requires=("wire",)),
            M("a11y", "Accessibility",
              "Accessible design works for people with different abilities.", 20, 2,
              "WCAG basics = the main accessibility rules | "
              "Color contrast = text must be easy to see | "
              "Text and touch size = easy to read and tap | "
              "Screen readers = how blind users use apps | "
              "Inclusive thinking = design for many situations",
              ["WCAG 2.2 Quick Reference @ https://www.w3.org/WAI/WCAG22/quickref/",
               "MDN: Accessibility @ https://developer.mozilla.org/en-US/docs/Learn/Accessibility"],
              "accessibility in ui ux design for beginners",
              "Audit one app screen and fix 5 accessibility issues.", requires=("visual",)),
            M("handoff", "Developer Handoff and Collaboration",
              "Designs only help if developers can build them correctly.", 15, 2,
              "Specs and measurements = what developers need | "
              "Exporting assets = icons and images | "
              "Comments and feedback = work with the team | "
              "Design reviews = explain your choices | "
              "Working in sprints = fit into the team plan",
              [FIGMA, M3], "figma developer handoff tutorial",
              "Prepare one screen for handoff with specs and exported assets.",
              requires=("ui",), optional=True),
            M("capstone", "Portfolio and Case Studies",
              "Hiring managers decide from your case studies, so make them clear.", 50, 2,
              "Pick two real problems = choose ideas you can explain | "
              "Show your process = research, ideas, tests and results | "
              "Write case studies = clear story, not only pretty screens | "
              "Build a simple portfolio site = easy to open and read | "
              "Interview and critique practice = explain your decisions",
              [IDF, FIGMA], "ux portfolio case study examples",
              "Publish two full case studies.", project=True),
        ]),
    ],
    final="Finish with two full case studies in a simple portfolio, then apply for junior roles.",
)

ROLES_B = [devops, marketing, cyber, ux]
