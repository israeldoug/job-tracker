"""Sample data for RoleFit demo.

SAMPLE_PAIRS is the 10-pair rotation ported from the in-chat widget v5/v7
(business-logic.ts SAMPLE_PAIRS). Pair 1 is the original verified sample
(72% Strong, 31/32, Hardware Support missing with the Python scorer).
Each pair is >=100 words per side so the 100-word guard passes.
"""

SAMPLE_CV_TEXT = """
Israel Emoefe
Warri, Nigeria | israelemoefe1@gmail.com | +234 810 399 3403

PROFILE
Computer Science graduate with substantial hands-on experience writing code and building software. Seeking a tech or programming role where that experience can be put to use. Strong communication, teamwork and problem solving skills with attention to detail.

SKILLS
Software programming: JavaScript, Python
Web development: HTML, CSS, React, responsive design, front-end development
Tools: Git, GitHub, GitHub Pages, deployment
Microsoft 365: Word, Excel, PowerPoint, Outlook, OneNote, Access and Publisher
Office: Microsoft Office, Google Sheets, Google Docs, Google Drive, data entry
Support: IT support, troubleshooting, customer support, record keeping, documentation, filing
Inventory: inventory management, stock tracking, low stock alerts, search and filters, charts
Other: communication, teamwork, problem solving, time management, attention to detail, reporting, presentations, research, adaptability, planning

PROJECTS
Stock Room - Inventory Tracker (Creator, Dec 2026)
Responsive React inventory app with add/edit/delete, steppers, live stock chart, search, filters and low-stock alerts. Built with JavaScript, React, HTML and CSS. Shows CRUD, search and filtering, charts, local storage and responsive design.
Live: israeldoug.github.io/stock-inventory-tracker/
GitHub: github.com/israeldoug/stock-inventory-tracker

JavaScript Lesson App (Creator, in progress)
Web app teaching JavaScript through interactive lessons and puzzles. Built with JavaScript, HTML and CSS. Shows front-end development, UI design and deployment on GitHub Pages.

EDUCATION
B.Sc. Computer Science, Federal University of Petroleum Resources (FUPRE), Effurun, 2026
Certificate pending
O'level (WAEC, 2019): 9 credits, including English Language and Mathematics

AVAILABILITY
Available for shift and field work, customer service, technical support and software installation.
"""

SAMPLE_JOB_TEXT = """
Junior Front-End Developer / IT Support - Warri, Nigeria

We are looking for a junior front-end developer to join our small tech team in Warri. You will build and maintain web pages, help customers with basic IT support, and keep our inventory records up to date.

What you will do:
- Build responsive web pages with HTML, CSS and JavaScript
- Work with React to build simple internal tools
- Help users with troubleshooting, software installation and hardware support
- Update stock records, do data entry in Microsoft Excel and Google Sheets
- Write short reports and documentation, and communicate clearly with customers
- Use Git and GitHub for version control and deployment

Requirements:
- JavaScript, HTML, CSS and a willingness to learn React
- Basic Python for small scripts and automation
- Microsoft Excel, Microsoft Word and Microsoft Office skills
- Good communication, teamwork and problem solving skills
- Attention to detail and time management
- Experience with inventory management or stock tracking is a plus
- Customer support experience is an advantage

Nice to have:
- GitHub Pages deployment experience
- Responsive design skills
- Record keeping and filing experience

Location: Warri, Delta State. On-site with shift work. Training provided for the right candidate who shows strong fundamentals in web development and a good attitude to learning.
"""

SAMPLE_PAIRS = [
    {
        "title": "Junior Web Developer",
        "cv": SAMPLE_CV_TEXT,
        "job": SAMPLE_JOB_TEXT,
    },
    {
        "title": "IT Support Assistant",
        "cv": "Adaeze Okoro - Warri, Delta State - adaeze@example.com. PROFILE: IT support graduate with experience in troubleshooting, networking, hardware support and software installation. Strong communication and customer support skills. Good at record keeping and documentation for a busy office helpdesk. SKILLS: IT support, troubleshooting, networking, hardware support, software installation, Windows, Linux, Microsoft Excel, Microsoft Word, Microsoft Outlook, Microsoft Office, Google Drive, Google Docs, customer support, communication, teamwork, problem solving, attention to detail, time management, record keeping, documentation, filing, reporting. EXPERIENCE Helpdesk Volunteer, University IT Centre, 2024-2025: resolved 200 tickets, set up Windows workstations, installed Microsoft Office, maintained asset records, supported networking and printers, wrote simple reports. EDUCATION B.Sc. Computer Science, FUPRE, 2025.",
        "job": "IT Support Assistant - Warri, Nigeria. We need an IT support assistant to run our office helpdesk. You will provide troubleshooting, networking help, hardware support and software installation for staff, keep records and document fixes, and communicate clearly with users. What you will do: Resolve IT support tickets and troubleshooting for Windows PCs and printers. Handle networking basics, hardware support and software installation. Maintain Microsoft Office tools including Excel, Word and Outlook. Use Google Drive and Google Docs for documentation and record keeping. Write reports, maintain filing and support customers across the office. Requirements: IT support, troubleshooting and networking knowledge. Hardware support and software installation experience. Microsoft Excel, Microsoft Word, Microsoft Outlook and Microsoft Office. Strong communication, teamwork, problem solving and attention to detail. Location: Warri, Delta State, on-site shift work.",
    },
    {
        "title": "Data Analyst",
        "cv": "Tunde Bello - Lagos, Nigeria - tunde@example.com. PROFILE: Data analyst with Python, Pandas, SQL, Microsoft Excel and reporting experience. Good at data analysis, charts, visualisation and turning raw data into clear decisions. Strong attention to detail and communication skills with a research mindset. SKILLS: Python, Pandas, NumPy, SQL, MySQL, PostgreSQL, Microsoft Excel, Excel Formulas, Google Sheets, data analysis, reporting, charts, visualisation, data entry, research, communication, teamwork, problem solving, critical thinking, attention to detail, time management, planning. PROJECTS Sales Dashboard, 2025: cleaned data with Python and Pandas, wrote SQL queries, built Excel formulas and pivot tables, produced charts and weekly reporting pack for a small retailer. Saved 5 hours per week. EDUCATION B.Sc. Mathematics, University of Lagos, 2024.",
        "job": "Data Analyst - Lagos, Nigeria. We need a data analyst to clean data, build reporting and create charts that help managers decide. You will use Python, Pandas, SQL and Microsoft Excel daily to answer business questions. What you will do: Perform data analysis with Python, Pandas and NumPy. Write SQL queries for MySQL and PostgreSQL databases. Build Excel Formulas, pivot tables and Google Sheets reports. Create charts and visualisation for weekly reporting. Do data entry checks, research trends and present findings. Requirements: Python, Pandas, SQL, Microsoft Excel and Excel Formulas. Data analysis, reporting, charts and visualisation skills. Attention to detail, problem solving, communication and teamwork. Research ability and time management. Location: Lagos, hybrid, full-time.",
    },
    {
        "title": "Document Control Officer",
        "cv": "Fatima Yusuf - Kano, Nigeria - fatima@example.com. PROFILE: Document control officer with experience in record keeping, filing, documentation and Microsoft Office. Very organised, strong attention to detail, good at scheduling and maintaining a single source of truth for engineering and project files across sites. SKILLS: Record keeping, document control, documentation, filing, office administration, administrative, Microsoft Word, Microsoft Excel, Microsoft Outlook, Microsoft PowerPoint, Microsoft Office, Google Docs, Google Drive, Google Sheets, communication, teamwork, time management, attention to detail, organisation, planning, scheduling, reporting, report writing, presentation. EXPERIENCE Document Controller, Construction Company, 2023-2025: controlled 1200 drawings, maintained transmittals, filing system, Word and Excel registers, produced weekly reports, supported audits and handover documentation. EDUCATION HND Business Administration, 2022.",
        "job": "Document Control Officer - Kano, Nigeria. We need a document control officer to manage drawings, registers and project documentation. You will own record keeping, filing and documentation quality across the office. What you will do: Control documents, maintain record keeping and filing systems. Use Microsoft Word, Microsoft Excel, Outlook and PowerPoint daily. Manage Google Docs and Google Drive with strict document control. Write report writing, produce reporting packs and presentation material. Support scheduling, office administration and audits. Requirements: Document control, record keeping, filing and documentation. Microsoft Office, Google Docs, Google Drive and Google Sheets. Attention to detail, organisation, planning and time management. Location: Kano, on-site.",
    },
    {
        "title": "Frontend Developer",
        "cv": "Chidi Nwosu - Enugu, Nigeria - chidi@example.com. PROFILE: Frontend developer focused on JavaScript, React, HTML, CSS and responsive design. Builds fast, accessible interfaces, knows UI design, can work with APIs and JSON. Uses Git, GitHub and deployment on GitHub Pages for every project. SKILLS: JavaScript, React, TypeScript, HTML, CSS, front-end development, web development, responsive design, UI design, API integration, JSON, Git, GitHub, GitHub Pages, deployment, communication, teamwork, problem solving, creativity, attention to detail, planning, critical thinking. PROJECTS Booking Widget, 2025: React and JavaScript build with API integration, JSON fetch, responsive design for mobile, deployed to GitHub Pages. 40 percent faster load than the old page. EDUCATION B.Sc. Computer Science, UNN, 2025.",
        "job": "Frontend Developer - Enugu, Nigeria. We need a frontend developer to build responsive customer pages with JavaScript and React. You will own front-end development from design to deployment. What you will do: Build web development features with JavaScript, React and TypeScript. Create responsive design and UI design that works on mobile. Do API integration with JSON and REST API endpoints. Use Git, GitHub and deployment to GitHub Pages. Collaborate with teamwork, problem solving and creativity. Requirements: JavaScript, React, HTML, CSS and front-end development. Responsive design, UI design and web development. API integration, JSON, Git and GitHub experience. Communication, attention to detail and planning. Location: Enugu, remote-friendly.",
    },
    {
        "title": "Customer Support",
        "cv": "Mary Johnson - Abuja, Nigeria - mary@example.com. PROFILE: Customer support specialist with experience in customer service, customer support, complaint handling and product knowledge. Excellent communication, teamwork, problem solving and report writing. Patient, reliable and good with scheduling under pressure. SKILLS: Customer service, customer support, complaint handling, product knowledge, communication, teamwork, problem solving, report writing, reporting, scheduling, adaptability, leadership, mentoring, attention to detail, time management, Microsoft Excel, Microsoft Word, Google Docs, data entry. EXPERIENCE Customer Support Rep, Telecom Company, 2022-2025: handled 80 calls per day, resolved complaints, wrote reports, maintained high satisfaction scores, trained new team members in customer service and product knowledge. EDUCATION BA English, University of Abuja, 2021.",
        "job": "Customer Support - Abuja, Nigeria. We need a customer support officer to help customers by phone and chat. You will handle enquiries, complaint handling and give accurate product knowledge until every case is closed. What you will do: Provide customer service and customer support on phone and chat. Handle complaint handling and escalate problems with problem solving. Share product knowledge and follow up until resolved. Write report writing and reporting for each shift. Use Microsoft Excel, Word and Google Docs to log cases. Requirements: Customer service, customer support and complaint handling. Strong communication, teamwork and adaptability. Report writing, reporting and scheduling discipline. Attention to detail and time management. Location: Abuja, shift work, weekends.",
    },
    {
        "title": "Admin Assistant",
        "cv": "Blessing Eze - Delta, Nigeria - blessing@example.com. PROFILE: Administrative assistant skilled in office administration, Microsoft Office, data entry, filing and scheduling. Good at communication, teamwork, attention to detail and keeping an office running smoothly for senior staff. SKILLS: Office administration, administrative, office admin, Microsoft Excel, Microsoft Word, Microsoft PowerPoint, Microsoft Outlook, Microsoft Office, Google Sheets, Google Docs, Google Drive, data entry, filing, record keeping, scheduling, communication, teamwork, attention to detail, time management, organisation, planning, presentation, reporting. EXPERIENCE Admin Assistant, Logistics Firm, 2023-2025: managed diaries and scheduling, data entry for 500 records per week, filing and record keeping, prepared presentation slides, ordered supplies, supported the office manager with daily admin. EDUCATION ND Office Technology, 2022.",
        "job": "Admin Assistant - Delta, Nigeria. We need an admin assistant to keep the office organised. You will handle office administration, data entry, filing and scheduling for the whole team. What you will do: Provide office administration and administrative support daily. Do data entry, record keeping and filing in Excel and Sheets. Use Microsoft Word, PowerPoint, Outlook, Google Docs and Drive. Manage scheduling, meetings and presentation preparation. Write reports and keep communication flowing with teamwork. Requirements: Office administration, data entry, filing and record keeping. Microsoft Office, Google Sheets, Docs and Drive. Scheduling, organisation, planning and attention to detail. Communication and time management. Location: Warri, Delta State, on-site weekdays.",
    },
    {
        "title": "Network Trainee",
        "cv": "Emeka Obi - Port Harcourt, Nigeria - emeka@example.com. PROFILE: Network trainee with Linux, networking, troubleshooting and hardware support basics. Eager to learn, strong problem solving, communication and teamwork. Comfortable with Windows and basic Python scripts for checking network status. SKILLS: Networking, Linux, Windows, troubleshooting, hardware support, software installation, IT support, Python, Microsoft Excel, Microsoft Word, Google Drive, communication, teamwork, problem solving, critical thinking, adaptability, attention to detail, research, planning. EXPERIENCE ICT Intern, University, 2024: helped set up lab networking, installed Linux and Windows, wrote small Python scripts to check network status, documented troubleshooting steps for the team and kept asset records. EDUCATION HND Electrical Engineering, 2025. CompTIA Network+ in progress.",
        "job": "Network Trainee - Port Harcourt, Nigeria. We are taking a network trainee to learn networking and IT support with our engineers. You will shadow real jobs and grow into a full network technician. What you will do: Learn networking, troubleshooting and hardware support on live sites. Help with Windows, Linux and software installation. Write Python scripts, use Google Drive and Microsoft Excel. Document research, configs and problem solving steps. Communicate with teamwork and adaptability. Requirements: Basic networking, troubleshooting, Linux and Windows. Hardware support and software installation interest. Problem solving, communication, attention to detail. Adaptability, quick learner and research skills. Location: Port Harcourt, Rivers State, field work.",
    },
    {
        "title": "QA Tester",
        "cv": "Aisha Bello - Abuja, Nigeria - aisha@example.com. PROFILE: QA tester with attention to detail, problem solving and research skills. Writes test cases, reports bugs clearly, checks JavaScript and web development features, understands how GitHub and deployment work for releases. SKILLS: Research, problem solving, attention to detail, critical thinking, communication, teamwork, planning, JavaScript, HTML, CSS, web development, front-end development, Git, GitHub, deployment, reporting, report writing, Microsoft Excel, Google Sheets, time management. EXPERIENCE QA Volunteer, Bootcamp Projects, 2024-2025: tested 20 web apps, wrote bug reports, recorded steps to reproduce, verified fixes, used Excel to track defects and reported progress weekly to the team. EDUCATION B.Sc. Computer Science, Baze University, 2025.",
        "job": "QA Tester - Abuja, Nigeria. We need a QA tester to find bugs before customers do. You will test JavaScript web development features, write test cases and report bugs with clear steps. What you will do: Test front-end development features on HTML, CSS and JavaScript. Write research-driven test cases and problem solving scripts. File reporting and report writing with clear steps. Check Git, GitHub and deployment builds before release. Track defects in Microsoft Excel and Google Sheets. Requirements: Attention to detail, problem solving, research, critical thinking. JavaScript, HTML, CSS and web development basics. Reporting, report writing, planning and communication. Teamwork and time management. Location: Abuja, hybrid.",
    },
    {
        "title": "General Office IT",
        "cv": "Samuel Osei - Warri, Nigeria - samuel@example.com. PROFILE: All-round office IT assistant who can do IT support, data entry, inventory and staff training. Good communication, teamwork, record keeping and time management. Comfortable with Microsoft Office and Google tools for small teams. SKILLS: IT support, technical support, data entry, inventory management, stock tracking, Microsoft Excel, Microsoft Word, Google Sheets, Google Docs, Google Drive, Microsoft Outlook, communication, teamwork, problem solving, record keeping, documentation, filing, scheduling, research, adaptability, attention to detail. EXPERIENCE Office IT Assistant, NGO, 2023-2025: supported 40 staff with IT support, did data entry, managed inventory and stock tracking, kept records and documentation, scheduled training sessions, solved daily computer problems for the office. EDUCATION Associate Degree in Computer Science, 2022.",
        "job": "General Office IT - Warri, Nigeria. We need a general office IT person to support staff and manage stock records. You will do everything from IT support to data entry in one small office. What you will do: Provide IT support and technical support to office staff. Handle data entry, inventory management and stock tracking. Manage Microsoft Excel, Word, Outlook, Google Sheets, Docs and Drive. Keep record keeping, documentation and filing up to date. Schedule sessions and communicate with clear teamwork. Requirements: IT support, data entry, inventory management and stock tracking. Microsoft Office and Google tools proficiency. Record keeping, documentation, filing and scheduling. Communication, problem solving, attention to detail. Location: Warri, Delta State, on-site.",
    },
]
