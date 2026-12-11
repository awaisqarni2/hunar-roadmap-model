from kb_core import M, Role

GH = "GitHub: Get started @ https://docs.github.com/en/get-started"
PYDOC = "Python official tutorial @ https://docs.python.org/3/tutorial/"
GITDOC = "Git documentation @ https://git-scm.com/doc"

data_analyst = Role(
    id="data_analyst", title="Data Analyst",
    aliases=["data analyst", "business data analyst", "Data Analyst"],
    intro="You turn numbers into answers that help a business decide what to do.",
    prereqs=[("Basic computer skills", "Use files, folders and a web browser comfortably."),
             ("School-level math", "Percentages, averages and reading simple graphs."),
             ("Simple English reading", "Most free learning material is in English.")],
    phases=[
        ("Foundations", "Learn the basic tools and ideas that every analyst uses.", [
            M("excel", "Spreadsheets with Excel",
              "Spreadsheets are the easiest way to look at data, and almost every company uses them.",
              30, 0,
              "Cells, rows and columns = how data is stored in a sheet | "
              "Formulas and functions = use SUM, AVERAGE and IF to calculate | "
              "Sorting and filtering = find the rows you need | "
              "Lookup functions = join two tables with XLOOKUP or VLOOKUP | "
              "Pivot tables = summarize a big table in a few clicks",
              ["Microsoft Excel help center @ https://support.microsoft.com/en-us/excel"],
              "excel for beginners full course",
              "Clean a small sales sheet and build a pivot table of sales by month.",
              tags=("excel",)),
            M("stats", "Statistics Basics",
              "Statistics helps you tell a real pattern from a lucky guess.",
              30, 0,
              "Mean, median and mode = ways to find the typical value | "
              "Spread = range and standard deviation show how varied data is | "
              "Probability basics = how likely something is to happen | "
              "Sampling = why a small group can represent many people | "
              "Correlation = two things move together, but one may not cause the other",
              ["Khan Academy: Statistics and probability @ https://www.khanacademy.org/math/statistics-probability"],
              "statistics for data analysis beginners",
              "Take a small dataset and describe it in 5 sentences using mean, median and spread.",
              tags=("statistics",)),
        ]),
        ("Core Data Skills", "Learn to pull, clean and study data with code.", [
            M("sql", "SQL for Data",
              "Most company data sits in databases, and SQL is the language to ask them questions.",
              45, 1,
              "SELECT and WHERE = read rows and filter them | "
              "GROUP BY and totals = count and add up by group | "
              "JOINs = combine data from two tables | "
              "Subqueries and CTEs = break a big question into steps | "
              "Window functions = rankings and running totals",
              ["PostgreSQL official tutorial @ https://www.postgresql.org/docs/current/tutorial.html",
               "Kaggle Learn: Intro to SQL @ https://www.kaggle.com/learn/intro-to-sql"],
              "sql tutorial for beginners full course",
              "Answer 10 business questions using a sample store database.",
              tags=("sql",)),
            M("python", "Python for Data Work",
              "Python lets you handle data that is too big or too messy for a spreadsheet.",
              40, 1,
              "Variables and data types = numbers, text and true/false values | "
              "Lists and dictionaries = store groups of values | "
              "Loops and functions = repeat work and reuse code | "
              "Reading files = open CSV files in code | "
              "Jupyter notebooks = write code and notes together",
              [PYDOC, "Kaggle Learn: Python @ https://www.kaggle.com/learn/python"],
              "python for data analysis beginners",
              "Write a script that reads a CSV file and prints the total of one column.",
              tags=("python",)),
            M("pandas", "Data Cleaning with pandas",
              "Real data is messy, and pandas is the main Python tool to clean and study it.",
              45, 1,
              "DataFrames = tables inside Python | "
              "Selecting and filtering = pick the rows and columns you need | "
              "Missing values and duplicates = find and fix bad data | "
              "Group and merge = summarize and join tables | "
              "Dates and text columns = clean common messy formats",
              ["pandas: Getting started @ https://pandas.pydata.org/docs/getting_started/index.html",
               "Kaggle Learn: Pandas @ https://www.kaggle.com/learn/pandas"],
              "pandas tutorial for beginners",
              "Clean a messy public dataset and write down every fix you made.",
              tags=("pandas",), requires=("python",)),
        ]),
        ("Showing Results", "Learn to show your findings so other people understand them.", [
            M("viz", "Data Visualization",
              "A clear chart can explain in 5 seconds what a table takes 5 minutes to show.",
              30, 1,
              "Choosing the right chart = bar, line, scatter and when to use each | "
              "Charts in Python = make plots with matplotlib | "
              "Labels, colors and titles = make charts easy to read | "
              "Common mistakes = misleading axes and too many colors | "
              "Data storytelling = turn a chart into a clear message",
              ["Matplotlib tutorials @ https://matplotlib.org/stable/tutorials/index.html",
               "Kaggle Learn: Data Visualization @ https://www.kaggle.com/learn/data-visualization"],
              "data visualization for beginners",
              "Make 3 charts from one dataset and write one sentence under each.",
              tags=("visualization",), requires=("stats",)),
            M("bi", "Dashboards with Power BI",
              "Many companies ask analysts to build dashboards that managers check every day.",
              35, 1,
              "Loading and shaping data = connect files and clean them | "
              "Data model = link tables with relationships | "
              "Measures with DAX basics = simple calculations for reports | "
              "Building a dashboard page = place charts and filters | "
              "Sharing reports = publish and refresh data",
              ["Power BI documentation @ https://learn.microsoft.com/en-us/power-bi/"],
              "power bi tutorial for beginners",
              "Build a one-page sales dashboard with 4 charts and 2 filters.",
              tags=("powerbi",), requires=("excel",), optional=True),
        ]),
        ("Advanced and Job-Ready", "Go deeper and prepare proof of your skills for employers.", [
            M("adv_sql", "Advanced SQL and Data Modeling",
              "Strong SQL is one of the most tested skills in analyst interviews.",
              35, 2,
              "Query speed basics = write queries that run faster | "
              "Views and temporary tables = reuse query results | "
              "Cohort and retention queries = study customers over time | "
              "Star schema = how data warehouses organize tables | "
              "Data quality checks = catch wrong numbers early",
              ["PostgreSQL: Queries @ https://www.postgresql.org/docs/current/queries.html"],
              "advanced sql window functions cohort analysis",
              "Write a retention query for a sample app and explain the result.",
              tags=("sql",), requires=("sql",)),
            M("ab", "A/B Testing and Business Metrics",
              "Companies use tests and metrics to decide what to change, and analysts run them.",
              25, 2,
              "Choosing metrics = pick numbers that match the goal | "
              "Hypothesis testing basics = ask if a result is just luck | "
              "Reading an A/B test = compare two versions fairly | "
              "Confidence intervals = how sure we are, in simple words | "
              "Writing recommendations = tell the team what to do next",
              ["Khan Academy: Statistics and probability @ https://www.khanacademy.org/math/statistics-probability"],
              "ab testing explained for beginners",
              "Analyze a sample A/B test and write a 1-page recommendation.",
              tags=("statistics",), requires=("stats",)),
            M("capstone", "Portfolio Projects and Job Preparation",
              "Employers hire people who can show real work, not only certificates.",
              40, 2,
              "Pick two real datasets = choose topics you find interesting | "
              "Write a project report = problem, steps, findings and advice | "
              "Publish on GitHub = make your work easy to find | "
              "Resume and LinkedIn = show skills and projects clearly | "
              "Interview practice = SQL questions and case studies",
              [GH, "Kaggle Datasets @ https://www.kaggle.com/datasets"],
              "data analyst portfolio project ideas",
              "Finish two projects and share them with a friend for feedback.",
              project=True),
        ]),
    ],
    final="Finish with two portfolio projects, then start applying and practicing interview questions.",
)

frontend = Role(
    id="frontend_web", title="Frontend Web Developer",
    aliases=["frontend developer", "web developer", "front-end developer"],
    intro="You build the parts of websites and apps that people see and click.",
    prereqs=[("Basic computer skills", "Use files, folders and a web browser comfortably."),
             ("A code editor", "Install and open VS Code or a similar editor."),
             ("Simple English reading", "Most free learning material is in English.")],
    phases=[
        ("Web Foundations", "Learn the three base skills of every website.", [
            M("html", "HTML Basics",
              "HTML is the skeleton of every web page.", 20, 0,
              "Page structure = html, head and body tags | "
              "Text, links and images = the basic building blocks | "
              "Lists and tables = show organized information | "
              "Forms = collect input from users | "
              "Semantic tags = header, nav, main and footer make pages clear",
              ["MDN: Learn HTML @ https://developer.mozilla.org/en-US/docs/Learn/HTML"],
              "html full course for beginners",
              "Build a simple one-page profile site with a list, an image and a form.",
              tags=("html",)),
            M("css", "CSS and Responsive Layout",
              "CSS makes a page look good on every screen size.", 35, 0,
              "Selectors and the box model = style elements and control spacing | "
              "Colors, fonts and units = make text easy to read | "
              "Flexbox = line up items in rows or columns | "
              "Grid = build full page layouts | "
              "Responsive design = make pages work on phones",
              ["MDN: Learn CSS @ https://developer.mozilla.org/en-US/docs/Learn/CSS"],
              "css full course for beginners flexbox grid",
              "Copy the layout of a simple landing page so it works on phone and laptop.",
              tags=("css",), requires=("html",)),
            M("git", "Git and GitHub Basics",
              "Git saves your work history, and every developer team uses it.", 15, 0,
              "Repository = a folder that Git tracks | "
              "Commit = save a snapshot of your work | "
              "Branches = try changes safely | "
              "Push and pull = share work with GitHub | "
              "Pull requests = ask others to review your change",
              [GITDOC, GH],
              "git and github for beginners",
              "Put your first site on GitHub with at least 10 clear commits.",
              tags=("git",)),
        ]),
        ("JavaScript", "Learn the language that makes web pages interactive.", [
            M("js", "JavaScript Fundamentals",
              "JavaScript adds logic and behavior to pages.", 60, 1,
              "Variables and data types = store numbers, text and true/false | "
              "Conditions and loops = make choices and repeat actions | "
              "Functions = reusable blocks of code | "
              "Arrays and objects = store lists and records | "
              "Debugging = find and fix mistakes with browser tools",
              ["MDN: Learn JavaScript @ https://developer.mozilla.org/en-US/docs/Learn/JavaScript"],
              "javascript full course for beginners",
              "Build a to-do list and a quiz game with plain JavaScript.",
              tags=("javascript",)),
            M("dom", "DOM and Browser Events",
              "The DOM lets JavaScript change what is on the page.", 30, 1,
              "Selecting elements = find things on the page | "
              "Changing content and styles = update the page with code | "
              "Events = react to clicks and typing | "
              "Form checks = validate what users enter | "
              "Browser storage = remember data inside the browser",
              ["MDN: Document Object Model @ https://developer.mozilla.org/en-US/docs/Web/API/Document_Object_Model"],
              "javascript dom manipulation tutorial",
              "Add a dark-mode button that remembers the choice.",
              requires=("js", "html")),
            M("api", "Async JavaScript and APIs",
              "Most apps load data from servers, and this is how you do it.", 30, 1,
              "Callbacks and promises = handle work that takes time | "
              "async and await = write waiting code in a simple way | "
              "Fetch = ask a server for data | "
              "JSON = the common data format | "
              "Loading and error states = show the right message to users",
              ["MDN: Asynchronous JavaScript @ https://developer.mozilla.org/en-US/docs/Learn/JavaScript/Asynchronous"],
              "javascript fetch api async await tutorial",
              "Build a weather or movie search page using a free public API.",
              tags=("api",), requires=("js",)),
        ]),
        ("Modern Frontend", "Learn the tools most companies use to build big apps.", [
            M("react", "React",
              "React is the most used library for building app screens.", 55, 1,
              "Components = reusable pieces of a page | "
              "JSX = write HTML-like code in JavaScript | "
              "Props and state = pass data and remember changes | "
              "Hooks = useState and useEffect | "
              "Routing and forms = move between pages and collect input",
              ["React: Learn @ https://react.dev/learn"],
              "react js full course for beginners",
              "Rebuild your to-do app in React with add, delete and filter.",
              tags=("react",), requires=("js",)),
            M("ts", "TypeScript Basics",
              "TypeScript catches many mistakes before your code runs.", 25, 2,
              "Types = describe what data looks like | "
              "Interfaces and type aliases = name your data shapes | "
              "Functions and generics basics = type your reusable code | "
              "TypeScript with React = type props and state | "
              "Reading compiler errors = understand what the message means",
              ["TypeScript documentation @ https://www.typescriptlang.org/docs/"],
              "typescript for beginners crash course",
              "Convert one small React project from JavaScript to TypeScript.",
              tags=("typescript",), requires=("js",), optional=True),
            M("a11y", "Accessibility and Performance",
              "Good sites work for everyone and load fast.", 25, 2,
              "Semantic HTML = helps screen readers understand pages | "
              "Keyboard use = every action works without a mouse | "
              "Color contrast and alt text = easy to see and understand | "
              "Core Web Vitals = measures of page speed | "
              "Image and code loading tips = make pages lighter",
              ["MDN: Accessibility @ https://developer.mozilla.org/en-US/docs/Learn/Accessibility",
               "web.dev: Learn @ https://web.dev/learn"],
              "web accessibility and performance for beginners",
              "Test one of your pages with the keyboard only and fix 5 problems.",
              requires=("html", "css")),
        ]),
        ("Ship It", "Learn to test, publish and show your work.", [
            M("tools", "Build Tools, Testing and Deployment",
              "Real projects need tools to build, test and publish them.", 30, 2,
              "npm and packages = install ready-made code | "
              "Vite = start and build projects fast | "
              "Unit tests with Vitest = check your code automatically | "
              "Deploying to Netlify = put your site online | "
              "Environment variables = keep settings and keys out of code",
              ["Vite guide @ https://vite.dev/guide/", "Netlify docs @ https://docs.netlify.com/"],
              "vite react deploy netlify tutorial",
              "Deploy your React app and add 5 simple tests.",
              requires=("react",)),
            M("capstone", "Portfolio Projects and Job Preparation",
              "A live portfolio proves you can build real things.", 45, 2,
              "Plan two real projects = pick ideas people can use | "
              "Build with React = use what you learned | "
              "Write a clear README = explain what the project does | "
              "Deploy live links = let employers click and try | "
              "Interview practice = JavaScript and React questions",
              [GH, "GitHub Pages docs @ https://docs.github.com/en/pages"],
              "frontend developer portfolio projects ideas",
              "Publish two live projects and a simple portfolio page.",
              project=True),
        ]),
    ],
    final="Finish with two live portfolio projects, then start applying and practicing interviews.",
)

backend = Role(
    id="backend_python", title="Backend Developer (Python)",
    aliases=["backend developer", "python backend developer", "back-end developer"],
    intro="You build the hidden part of apps: servers, databases and APIs.",
    prereqs=[("Basic computer skills", "Use files, folders and a terminal window a little."),
             ("Basic logic", "Think step by step, like following a recipe."),
             ("Simple English reading", "Most free learning material is in English.")],
    phases=[
        ("Programming Foundations", "Learn the basics you need before building servers.", [
            M("python", "Python Basics",
              "Python is easy to read and widely used for backend work.", 40, 0,
              "Variables and data types = numbers, text and true/false | "
              "Lists, dictionaries and sets = store groups of values | "
              "Loops and functions = repeat work and reuse code | "
              "Modules and virtual environments = organize code and packages | "
              "Files and error handling = read files and handle mistakes",
              [PYDOC], "python full course for beginners",
              "Build a command-line expense tracker that saves data to a file.",
              tags=("python",)),
            M("git", "Git and GitHub Basics",
              "Git saves your work history and helps you work in teams.", 12, 0,
              "Repository = a folder that Git tracks | "
              "Commit = save a snapshot | "
              "Branches = try changes safely | "
              "Push and pull = share work | "
              "Pull requests = ask for review",
              [GITDOC, GH], "git and github for beginners",
              "Put your expense tracker on GitHub with clear commits.",
              tags=("git",)),
            M("web", "How the Web and HTTP Work",
              "A backend answers requests, so you must know how requests work.", 15, 0,
              "Client and server = who asks and who answers | "
              "HTTP methods = GET, POST, PUT and DELETE | "
              "Status codes = 200, 404 and 500 and what they mean | "
              "Headers and cookies = extra information in each request | "
              "JSON and REST ideas = common ways apps talk",
              ["MDN: HTTP overview @ https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview"],
              "how http works for beginners",
              "Use your browser's network tab to inspect 3 requests and explain them.",
              tags=("networking",)),
        ]),
        ("Building APIs", "Learn to build services that other apps can use.", [
            M("fastapi", "Building APIs with FastAPI",
              "FastAPI is a modern, fast way to build Python APIs.", 40, 1,
              "Routes and path parameters = define the URLs of your API | "
              "Request bodies with Pydantic = check incoming data | "
              "Validation and error replies = send helpful errors | "
              "Dependencies = reuse code across routes | "
              "Async endpoints and auto docs = faster handling and free documentation",
              ["FastAPI tutorial @ https://fastapi.tiangolo.com/tutorial/"],
              "fastapi tutorial for beginners",
              "Build a notes API with create, read, update and delete.",
              tags=("api",), requires=("python", "web")),
            M("sql", "Databases and SQL (PostgreSQL)",
              "Almost every app stores data in a database.", 40, 1,
              "Tables and data types = how data is organized | "
              "SELECT, INSERT, UPDATE and DELETE = the four main actions | "
              "JOINs = combine data from many tables | "
              "Indexes = make queries fast | "
              "Transactions = keep data safe when many things happen",
              ["PostgreSQL official tutorial @ https://www.postgresql.org/docs/current/tutorial.html"],
              "postgresql tutorial for beginners",
              "Design a small database for a library and write 10 queries.",
              tags=("sql",)),
            M("orm", "SQLAlchemy and Data Modeling",
              "An ORM lets you use the database from Python code.", 30, 1,
              "Models = Python classes that match tables | "
              "Sessions and queries = read and write data | "
              "Relationships = link tables in code | "
              "Migrations with Alembic = change the database safely | "
              "Schema design = plan tables that will not cause trouble later",
              ["SQLAlchemy tutorial @ https://docs.sqlalchemy.org/en/20/tutorial/"],
              "sqlalchemy tutorial fastapi postgresql",
              "Connect your notes API to PostgreSQL using SQLAlchemy.",
              requires=("python", "sql")),
            M("auth", "Authentication and Security Basics",
              "Apps must know who the user is and keep data safe.", 25, 1,
              "Password hashing = never store plain passwords | "
              "Tokens (JWT) = prove who the user is | "
              "Roles and permissions = control who can do what | "
              "Common attacks = SQL injection and XSS in simple words | "
              "Keeping secrets safe = hide keys and passwords",
              ["OWASP Top Ten @ https://owasp.org/www-project-top-ten/",
               "FastAPI: Security @ https://fastapi.tiangolo.com/tutorial/security/"],
              "fastapi jwt authentication tutorial",
              "Add sign-up, login and protected routes to your API.",
              tags=("security",), requires=("fastapi",)),
        ]),
        ("Quality and Delivery", "Learn to test, ship and improve your services.", [
            M("test", "Testing with pytest",
              "Tests help you change code without breaking things.", 20, 1,
              "Writing simple tests = check one thing at a time | "
              "Fixtures = reusable test setup | "
              "Testing API routes = call your API in tests | "
              "Mocking = fake slow or risky parts | "
              "Coverage = see which code is tested",
              ["pytest: Get started @ https://docs.pytest.org/en/stable/getting-started.html"],
              "pytest tutorial for beginners",
              "Write 15 tests for your API.", tags=("testing",), requires=("python",)),
            M("docker", "Docker and Deployment",
              "Docker packages your app so it runs the same everywhere.", 30, 2,
              "Images and containers = packaged apps that run anywhere | "
              "Dockerfile = the recipe for your image | "
              "Docker Compose = run app and database together | "
              "Environment settings = change settings without changing code | "
              "Deploying a container = put your app online",
              ["Docker: Get started @ https://docs.docker.com/get-started/"],
              "docker tutorial for beginners",
              "Run your API and PostgreSQL together with Docker Compose.",
              tags=("docker",)),
            M("cache", "Caching, Queues and Performance",
              "Fast apps keep users happy and save money.", 30, 2,
              "Why caching helps = reuse answers you already know | "
              "Redis basics = a fast in-memory store | "
              "Background jobs and queues = do slow work later | "
              "Pagination and rate limits = protect your API | "
              "Finding slow code = measure before you fix",
              ["Redis documentation @ https://redis.io/docs/latest/"],
              "redis caching tutorial python",
              "Add caching to one slow endpoint and measure the speed-up.",
              requires=("fastapi",), optional=True),
            M("capstone", "Portfolio Projects and Job Preparation",
              "A deployed project shows you can build and ship real services.", 45, 2,
              "Plan one full project = API, database, login and tests | "
              "Deploy it online = share a live link | "
              "Write documentation = README and API examples | "
              "Resume and GitHub = show your best work first | "
              "Interview practice = Python, SQL and API questions",
              [GH, "FastAPI: Deployment @ https://fastapi.tiangolo.com/deployment/"],
              "backend developer portfolio project ideas python",
              "Deploy a full project with login, database, tests and docs.",
              project=True),
        ]),
    ],
    final="Finish with one deployed project that has login, a database and tests, then start applying.",
)

ml = Role(
    id="ml_engineer", title="Machine Learning Engineer",
    aliases=["ML engineer", "machine learning engineer", "AI engineer"],
    intro="You build systems that learn from data and put them into real products.",
    prereqs=[("Basic computer skills", "Use files, folders and a terminal window a little."),
             ("School-level algebra", "Work with equations and read graphs."),
             ("Simple English reading", "Most free learning material is in English.")],
    phases=[
        ("Math and Python", "Learn the language and math that machine learning needs.", [
            M("python", "Python Basics",
              "Python is the main language of machine learning.", 40, 0,
              "Variables and data types = numbers, text and true/false | "
              "Lists and dictionaries = store groups of values | "
              "Loops and functions = repeat work and reuse code | "
              "Files and modules = organize your code | "
              "Virtual environments = keep project packages separate",
              [PYDOC, "Kaggle Learn: Python @ https://www.kaggle.com/learn/python"],
              "python full course for beginners",
              "Write 10 small programs, such as a word counter and a number guesser.",
              tags=("python",)),
            M("math", "Math for Machine Learning",
              "Models are built from math, so basic math helps you understand them.", 45, 0,
              "Vectors and matrices = lists and tables of numbers | "
              "Matrix multiplication = how layers combine numbers | "
              "Derivatives and gradients = how fast things change | "
              "Probability and distributions = describe uncertainty | "
              "Mean, variance and correlation = summarize data",
              ["Khan Academy: Linear algebra @ https://www.khanacademy.org/math/linear-algebra",
               "Khan Academy: Statistics and probability @ https://www.khanacademy.org/math/statistics-probability"],
              "math for machine learning beginners",
              "Solve 20 practice problems and explain gradients in your own words.",
              tags=("math",)),
            M("numpy_pandas", "NumPy and pandas",
              "These two tools handle almost all data work in Python.", 30, 0,
              "NumPy arrays = fast lists of numbers | "
              "Indexing and array math = pick and calculate quickly | "
              "DataFrames = tables inside Python | "
              "Missing data = find and fix empty values | "
              "Grouping and plotting = summarize and show data",
              ["NumPy: Absolute beginners @ https://numpy.org/doc/stable/user/absolute_beginners.html",
               "pandas: Getting started @ https://pandas.pydata.org/docs/getting_started/index.html"],
              "numpy pandas tutorial for beginners",
              "Clean and summarize one public dataset.",
              tags=("pandas",), requires=("python",)),
        ]),
        ("Classic Machine Learning", "Learn the core methods that solve most real problems.", [
            M("mlbasics", "Machine Learning Basics with scikit-learn",
              "Classic models solve many business problems and teach core ideas.", 50, 1,
              "Supervised and unsupervised learning = learning with and without answers | "
              "Linear and logistic regression = simple prediction models | "
              "Decision trees and random forests = rule-based models | "
              "Train and test split = check on data the model has not seen | "
              "Overfitting = learning noise instead of the real pattern",
              ["scikit-learn user guide @ https://scikit-learn.org/stable/user_guide.html",
               "Kaggle Learn: Intro to Machine Learning @ https://www.kaggle.com/learn/intro-to-machine-learning"],
              "machine learning with scikit-learn tutorial",
              "Predict house prices and compare 3 models.",
              tags=("ml",), requires=("numpy_pandas", "math")),
            M("eval", "Model Evaluation and Feature Engineering",
              "A model is only useful if you can measure it and improve it.", 30, 1,
              "Accuracy, precision and recall = different ways to measure results | "
              "Cross-validation = test the model many times | "
              "Imbalanced data = when one answer is rare | "
              "Feature engineering = create better inputs | "
              "Hyperparameter tuning = adjust model settings",
              ["scikit-learn: Model evaluation @ https://scikit-learn.org/stable/modules/model_evaluation.html",
               "Kaggle Learn: Feature Engineering @ https://www.kaggle.com/learn/feature-engineering"],
              "model evaluation precision recall explained",
              "Improve one model by 5 percent and explain what helped.",
              requires=("mlbasics",)),
        ]),
        ("Deep Learning", "Learn neural networks and modern language models.", [
            M("dl", "Deep Learning with PyTorch",
              "Deep learning powers images, speech and modern language tools.", 60, 1,
              "Tensors = number arrays that can use a GPU | "
              "Neural networks = layers that learn patterns | "
              "Training loop and loss = how a model improves | "
              "Convolutional networks = models for images | "
              "Saving and loading models = reuse your trained work",
              ["PyTorch tutorials @ https://pytorch.org/tutorials/beginner/basics/intro.html",
               "Google ML Crash Course @ https://developers.google.com/machine-learning/crash-course"],
              "pytorch tutorial for beginners deep learning",
              "Train an image classifier on a small public dataset.",
              tags=("deep",), requires=("mlbasics",)),
            M("nlp", "NLP and Transformers",
              "Language models are everywhere, and many jobs ask for this skill.", 40, 2,
              "Text as tokens = how computers read words | "
              "Transformers in simple words = the idea behind modern models | "
              "Pretrained models = reuse models others trained | "
              "Fine-tuning a small model = adapt a model to your data | "
              "Checking model quality = test answers carefully",
              ["Hugging Face Learn @ https://huggingface.co/learn"],
              "hugging face transformers tutorial for beginners",
              "Fine-tune a small model for a simple text task.",
              requires=("dl",), optional=True),
        ]),
        ("Production", "Learn to put models into real use.", [
            M("mlops", "MLOps: Tracking, Packaging and Serving",
              "A model that nobody can use has no value, so you must ship it.", 40, 2,
              "Experiment tracking = record what you tried | "
              "Packaging code and models = make results repeatable | "
              "Serving with an API = let apps call your model | "
              "Docker for models = run anywhere | "
              "Monitoring after launch = notice when quality drops",
              ["MLflow documentation @ https://mlflow.org/docs/latest/",
               "FastAPI tutorial @ https://fastapi.tiangolo.com/tutorial/"],
              "mlops tutorial mlflow fastapi docker",
              "Serve one trained model through an API and track 5 experiments.",
              requires=("mlbasics",)),
            M("capstone", "Portfolio Projects and Job Preparation",
              "Projects that run end to end show you can do real ML work.", 50, 2,
              "Pick two end-to-end projects = from data to a working demo | "
              "Train and compare models = explain why you chose one | "
              "Deploy one project as an API = show it live | "
              "Write a project report = problem, method, results and limits | "
              "Interview practice = ML concepts and coding questions",
              [GH, "Kaggle Datasets @ https://www.kaggle.com/datasets"],
              "machine learning portfolio project ideas",
              "Finish two projects and deploy one.", project=True),
        ]),
    ],
    final="Finish with two end-to-end projects, one of them deployed, then start applying.",
)

ROLES_A = [data_analyst, frontend, backend, ml]
