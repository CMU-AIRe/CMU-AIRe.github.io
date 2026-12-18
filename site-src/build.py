#!/usr/bin/env python3
"""Builds the AIRe Lab website.

Everything you are likely to edit is in this folder:
  - this file: people, the blog switch, page text;
  - papers/<year>.json: the publication list, one file per year;
  - content/: text of locally hosted blog posts;
  - manifest.json: which figure each paper shows (images live in ../media/papers/).

Run from anywhere:  python3 site-src/build.py
It writes the pages (index.html, people.html, ...) to the repository root, which
GitHub Pages serves as https://cmu-aire.github.io/. Commit the result.
"""
import html
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

HERE = Path(__file__).resolve().parent  # site-src/: the sources
OUT = HERE.parent                         # the repository root: what the website serves
META = HERE / "papers"

# ---------------------------------------------------------------- people

# Lab members: (group, name, role, research interests, homepage, photo). Groups are shown in the
# order they first appear here. The homepage and People page share the sorted list below.
# A photo is a file in media/. Until it exists, display the person's initials.
MEMBERS = [
    ("Faculty", "Aviral Kumar", "Assistant Professor, Computer Science and Machine Learning", "",
     "https://aviralkumar2907.github.io/", "aviral.jpg"),
    ("PhD students", "Anikait Singh", "PhD student at Stanford",
     "How AI agents explore new environments and adapt to open-ended research problems.",
     "https://asap7772.github.io/", "people/anikait-singh.jpg"),
    ("PhD students", "Apurva Gandhi", "PhD in Computer Science",
     "Reinforcement learning, agents and multi-agent systems, LLMs and inference-time scaling.",
     "https://apga.github.io/", "people/apurva-gandhi.jpg"),
    ("PhD students", "Zheyuan Hu", "PhD in Robotics", "Scaling robot foundation models.",
     "https://huzheyuan.io/", "zheyuan.jpg"),
    ("PhD students", "Nathan S. de Lara", "PhD in Machine Learning", "Off-policy learning.",
     "https://delara38.github.io/", "people/nathan-s-de-lara.jpg"),
    ("PhD students", "Max Sobol Mark", "PhD in Computer Science", "Reinforcement learning with and for pre-trained policies and large datasets.",
     "https://maxsobolmark.com/", "max.jpg"),
    ("PhD students", "Yuxiao Qu", "PhD in Machine Learning", "The intersection of reinforcement learning and foundation models.",
     "https://cohenqu.github.io/", "people/yuxiao-qu.jpg"),
    ("PhD students", "Ian Wu", "PhD in Machine Learning", "Making LLMs smarter and better at learning.",
     "https://ianyhwu.github.io/", "people/ian-wu.jpg"),
    ("PhD students", "Lehong Wu", "PhD in Machine Learning", "Robot foundation models and reinforcement learning.",
     "https://lehongwu.github.io/", "people/lehong-wu.jpg"),
    ("Master's and undergraduate students", "Shashwat Chandra", "MS in Machine Learning",
     "Reinforcement learning on open-ended tasks, post-training and interpretability.",
     "https://shashwatchandra.com/", "people/shashwat-chandra.jpg"),
    ("Master's and undergraduate students", "Naveen Enock", "Undergraduate researcher",
     "Robot learning for long-horizon tasks.",
     "https://www.linkedin.com/in/naveen-enock/", "people/naveen-enock.jpg"),
    ("Master's and undergraduate students", "Saksham Singh", "MS in Machine Learning",
     "Autonomous RL in the real world for long-horizon manipulation tasks, and pre-training recipes for generalist robot policies.",
     "https://github.com/saksham002", "people/saksham-singh.jpg"),
    ("Master's and undergraduate students", "Kshitiz", "MS in Robotics",
     "Reinforcement learning, robotic manipulation and autonomous self-improvement.",
     "https://kshitiz-1225.github.io/", "people/kshitiz.jpg"),
    ("Master's and undergraduate students", "Sreyas Venkataraman", "MS in Robotics",
     "Exploration, new architectures and training foundation models.",
     "https://vsreyas.github.io/", "people/sreyas-venkataraman.jpg"),
    ("Master's and undergraduate students", "Philip Han", "Undergraduate researcher", "Robot learning and machine learning.",
     "https://yangphiliphan.com/", "people/philip-han.jpg"),
    ("Master's and undergraduate students", "Jojo Li", "Undergraduate researcher", "Robot learning for long-horizon manipulation tasks.",
     "https://www.linkedin.com/in/jojoli0430/", "people/jojo-li.jpg"),
    ("Master's and undergraduate students", "Niharika Pant", "MS in Mechanical Engineering", "Robotics and controls.",
     "https://www.linkedin.com/in/niharika-pant/", "people/niharika-pant.jpg"),
    ("Master's and undergraduate students", "Nir Pechuk", "BS in Computer Science",
     "Generalizing, data-efficient and exploratory reinforcement learning, especially in robotics.",
     "https://nirpechuk.github.io/", "people/nir-pechuk.jpg"),
    ("Master's and undergraduate students", "Alan Wei", "Undergraduate researcher",
     "Robot learning and reasoning with language.",
     "https://www.linkedin.com/in/liminwei/", "people/alan-wei.jpg"),
    ("Master's and undergraduate students", "Robyn Wu", "Undergraduate researcher", "Robot learning.",
     "https://www.linkedin.com/in/robynwuprofile/", "people/robyn-wu.jpg"),
    ("Master's and undergraduate students", "Gene Yang", "Undergraduate researcher", "How models can do research.",
     "https://3n3g.github.io/", "people/gene-yang.jpg"),
    ("Master's and undergraduate students", "Jeff Yu", "BS in Computer Science", "Teaching robots to do cool tasks.",
     "https://github.com/A-Speedy-Giraffe", "people/jeff-yu.jpg"),
    ("Master's and undergraduate students", "Ivan Zhang", "BS in Computer Science",
     "Natural language and simulation-based methods for robot manipulation.",
     "https://enspikondplusplus.github.io/", "people/ivan-zhang.jpg"),
    ("Affiliated researchers and collaborators", "Hao Bai", "PhD at UIUC", "",
     "https://biechi.github.io/", "people/hao-bai.jpg"),
    ("Affiliated researchers and collaborators", "Kevin Han", "PhD student at CMU",
     "Language models for scientific discovery and large-scale atomistic simulations.",
     "https://kevinxhan.com/", "people/kevin-han.jpg"),
    ("Affiliated researchers and collaborators", "Vansh Kapoor", "Research assistant",
     "Principled algorithms for RL and generative modeling, with applications to foundation model reasoning, post-training and robotics.",
     "https://vansh28kapoor.github.io/", "people/vansh-kapoor.jpg"),
    ("Affiliated researchers and collaborators", "Taeyoun Kim", "PhD at NYU",
     "Using RL to understand model capability and complexity, and to optimize model training.",
     "https://danielkty.github.io/", "people/taeyoun-kim.jpg"),
    ("Affiliated researchers and collaborators", "Violet Xiang", "PhD student at Stanford",
     "AI for scientific discovery, test-time learning and creative writing.",
     "https://violetxi.github.io/", "people/violet-xiang.jpg"),
    ("Affiliated researchers and collaborators", "Qixin Xu", "Visiting researcher", "Continual learning and agentic RL.",
     "https://scholar.google.com/citations?user=AvbV0HcAAAAJ", "people/qixin-xu.jpg"),
    ("Alumni", "Bhavya Agrawalla", "", "",
     "https://agrawallabhavya.github.io/", "bhavya.jpg"),
    ("Alumni", "Khush Agrawal", "MS in Robotics at CMU → Tesla Optimus", "",
     "https://khush3.github.io/", "khush.jpg"),
    ("Alumni", "Preston Fu", "BS in CS at Berkeley → PhD at UW", "",
     "https://www.prestonfu.com/", "people/preston-fu.jpg"),
    ("Alumni", "Katie Kang", "PhD at Berkeley → Anthropic", "",
     "http://katiekang.com/", "people/katie-kang.jpg"),
    ("Alumni", "Oleg Rybkin", "Postdoc at Berkeley → Cursor / SpaceX AI", "",
     "https://olehrybkin.com/", "people/oleg-rybkin.jpg"),
    ("Alumni", "Amrith Setlur", "PhD at CMU → OpenAI → Faculty at Cornell Tech", "",
     "https://ars22.github.io/", "people/amrith-setlur.jpg"),
    ("Alumni", "Matthew Y.R. Yang", "MS in ML at CMU → PhD at MIT", "",
     "https://www.matthewyryang.com/", "matthew.jpg"),
]

# Other spellings of members' names used in paper author lists, so their papers link to them.
MEMBER_SPELLINGS = {
    "Matthew Yang": "Matthew Y.R. Yang",
    "Matthew Y. R. Yang": "Matthew Y.R. Yang",
    "Jeffrey Yu": "Jeff Yu",
    "Yizhou Li": "Jojo Li",
    "Limin Wei": "Alan Wei",
    "Oleh Rybkin": "Oleg Rybkin",
}

# Keep advising labels out of names used for paper matching and profile links.
CO_ADVISED = {"Anikait Singh"}

STUDENT_GROUPS = {"PhD students", "Master's and undergraduate students"}
COMPOUND_SURNAMES = {"Nathan S. de Lara": "de Lara", "Max Sobol Mark": "Sobol Mark"}
GROUP_ORDER = list(dict.fromkeys(m[0] for m in MEMBERS))


def member_sort_key(member):
    group, name = member[:2]
    surname = COMPOUND_SURNAMES.get(name, name.split()[-1]) if group in STUDENT_GROUPS else ""
    return GROUP_ORDER.index(group), surname.casefold(), name.casefold()


MEMBERS.sort(key=member_sort_key)

# The optional Q-learning gridworld appears below the lab introduction.
SHOW_GRIDWORLD = False


def is_preprint(paper):
    """Not yet published at a venue: still only on arXiv or bioRxiv."""
    return paper["venue"].split(" ")[0].lower() in ("arxiv", "biorxiv")

# Teaser shown when a paper is opened on the home page: (kind, file, width, height, description[, poster]).
MEDIA = {
    "ideataste": ("image", "ideataste.jpg", 1000, 249, "How human and AI scientists cite prior work and propose new papers"),
    "librarian_agents": ("image", "librarian_agents.jpg", 1000, 335, "An agent building a workspace from a corpus, then searching it to answer a query"),
    "magicbeanstalk": ("image", "magicbeanstalk.jpg", 1000, 416, "Problem difficulty across training data, showing a band of useful difficulty"),
    "seeq": ("image", "seeq.jpg", 1000, 400, "Pretraining a generalist value function and using it to steer a robot policy"),
    "r3_robot_reasoning": ("image", "r3_robot_reasoning.jpg", 1000, 667, "Two-stage training of a robot policy that reasons in language"),
    "generalist_adaptation_minimal_data": ("image", "generalist_adaptation_minimal_data.jpg", 1000, 400, "Adapting a pretrained robot policy from one demonstration with residual RL"),
    "mirror": ("image", "mirror.jpg", 1000, 470, "The same problem given as an image, as text, or both, with a teacher chosen per problem"),
    "digirl": ("video", "digirl.mp4", 800, 440, "An agent operating an Android phone while its success rate rises", "digirl.jpg"),
    "steering_generalists": ("video", "vgps.mp4", 800, 396, "A robot arm choosing between proposed actions using a value function", "vgps.jpg"),
    "llmcognition@icml": ("image", "rise.jpg", 1000, 563, "A language model improving its answer over several turns"),
    "stop_regressing": ("image", "stop.png", 640, 534, "A scalar target spread over neighbouring bins as a Gaussian histogram"),
    "parl": ("image", "parl.jpg", 1000, 445, "Actions from a base policy filtered and refined using Q-values"),
    "efficient_rl_finetune": ("image", "wsrl.jpg", 941, 431, "Return over time when fine-tuning online without the offline data"),
    "rewarding_progress": ("image", "prm.jpg", 1000, 283, "Search over reasoning steps guided by a process verifier"),
    "value_learning_bottleneck": ("image", "offrl.jpg", 1000, 654, "Actions chosen by two policy extraction methods"),
}

SITE = "https://cmu-aire.github.io/"
CONTACT = "aviralku@andrew.cmu.edu"

# Show the blog index, navigation link and RSS feed.
SHOW_BLOG = True
BLOG_LABEL = "Blog posts"

# (URL or local filename, title, byline, ISO date, display date, summary, content file)
# Write summaries in the lab's first-person voice and keep the original bylines.
# Use None for the content file when the article lives on the author's site.
NEW_POSTS = [
    ("https://maxsobolmark.com/optimist/",
     "Optimist: An Open-Source Model for Controlling Any Robot, Zero-Shot",
     "Max Sobol Mark, Sreyas Venkataraman, Nir Pechuk, Alan Wei, Anthony Liang, Aviral Kumar",
     "2026-12", "December 2026",
     "Optimist predicts what a scene could look like next and uses that prediction to choose an action. "
     "We show that this lets the robot policy work on hardware it never saw during training.", None),
    ("https://violetxi.github.io/self-pretraining/",
     "Self-Pretraining at Test Time Enables Self-Improvement",
     "Violet Xiang, Muhammad Khalifa, Ian Wu, Apurva Gandhi, Nick Haber, Aviral Kumar",
     "2026-12", "December 2026",
     "Can a language model learn from its own notes? We test this idea on legal reasoning, "
     "equation proving and assignments from a deep learning course.", None),
    ("https://cmu-aire.github.io/RIME/",
     "RIME: How to Train Memory Writing for Continual Learning",
     "Qixin Xu, Yuxiao Qu, Ian Wu, Aviral Kumar",
     "2026-11", "November 2026",
     "What should an agent remember after finishing a task? With RIME, we reward agents "
     "based on how much their notes help them solve later tasks.", None),
]

POSTS = NEW_POSTS + [
    ("https://huggingface.co/spaces/lm-provers/qed-nano-blogpost#introducing-qed-nano-a-4b-model-for-olympiad-level-proofs",
     "QED-Nano: Teaching a Tiny Model to Prove Hard Theorems",
     "LM Provers Team",
     "2026-02-15", "February 2026",
     "How can a model with four billion parameters write proofs for math olympiads? "
     "We trained QED-Nano with grading rubrics and taught it to summarize and revise long proofs.", None),
    ("https://compute-optimal-rl-llm-scaling.github.io/",
     "IsoCompute Playbook: Optimally Scaling Sampling Compute for RL Training of LLMs",
     "Zhoujun Cheng, Yutao Xie, Yuxiao Qu, Amrith Setlur, Shibo Hao, Varad Pimpalkhute, Tongtong Liang, "
     "Feng Yao, Zhengzhong Liu, Eric Xing, Virginia Smith, Ruslan Salakhutdinov, Zhiting Hu, Taylor Killian, Aviral Kumar",
     "2026-01", "January 2026",
     "With a fixed training budget, should a model try more problems or sample more answers per problem? "
     "We show how the best balance changes as the budget grows.", None),
    ("https://blog.ml.cmu.edu/2025/11/26/how-to-explore-to-scale-rl-training-of-llms-on-hard-problems/",
     "How to Explore to Scale RL Training of LLMs on Hard Problems?",
     "Yuxiao Qu, Amrith Setlur, Virginia Smith, Ruslan Salakhutdinov, Aviral Kumar",
     "2025-11-26", "November 2025",
     "When a model rarely finds a correct answer, it gets little feedback from training. "
     "We show how combining existing skills or using hints can help it discover solutions.", None),
    ("https://value-scaling.github.io/",
     "Scaling Laws for Value-Based RL",
     "Preston Fu, Oleh Rybkin, Aviral Kumar",
     "2025-09", "September 2025",
     "Results from small training runs can help predict how much a larger run will improve a policy. "
     "In two studies, we examine how to divide compute between model size and training time.", None),
    ("https://pinnate-flare-8f3.notion.site/Sharpening-or-Discovery-RL-or-Meta-RL-How-RL-Improves-LLM-Reasoning-20628c119540805cac48e8492638d88e",
     "Sharpening or Discovery, RL or Meta RL? How RL Improves LLM Reasoning",
     "Amrith Setlur, Aviral Kumar",
     "2025-07", "July 2025",
     "Does reinforcement learning make familiar solutions more likely, or can it teach a model "
     "to discover new ways of reasoning? We examine evidence for both effects.", None),
    ("https://blog.ml.cmu.edu/2025/01/08/optimizing-llm-test-time-compute-involves-solving-a-meta-rl-problem/",
     "Optimizing Test-Time Compute Involves Solving a Meta RL Problem",
     "Amrith Setlur, Yuxiao Qu, Matthew Yang, Lunjun Zhang, Virginia Smith, Aviral Kumar",
     "2025-01-08", "January 2025",
     "How should a model spend extra time on a difficult question? We show how meta-reinforcement "
     "learning helps it use earlier attempts to decide what to try next.", None),
]
# Keep team bylines intact while linking posts to the credited lab members.
BLOG_TEAMS = {
    "LM Provers Team": ("Aviral Kumar", "Yuxiao Qu", "Amrith Setlur", "Ian Wu"),
}

LOCAL_POSTS = [entry for entry in POSTS if entry[-1] is not None]

# Move a post back to POSTS to include it on the site again.
ARCHIVED_POSTS = [
    ("blog-rl-perspectives-2024.html", "Some Perspectives on Reinforcement Learning Research", "Aviral Kumar",
     "2025-01-01", "January 2025",
     "The guiding principles behind our research, and a summary of our work in 2024 on deep RL algorithms "
     "and RL for foundation models.", "rl-perspectives-2024.html"),
]


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


esc = html.escape

PERSON_ID = {}  # every spelling of a name -> that person's id
for _, name, *_ in MEMBERS:
    PERSON_ID[name] = slug(name)
for spelling, name in MEMBER_SPELLINGS.items():
    PERSON_ID[spelling] = PERSON_ID[name]


def member_photo(file):
    """The photo's path under media/, or None while it has not been added yet."""
    return file if file and (OUT / "media" / file).exists() else None

# ---------------------------------------------------------------- papers


def short_venue(text):
    """'International Conference on Machine Learning (ICML), 2024' -> ('ICML 2024', '')"""
    head, _, note = text.partition(";")
    match = re.search(r"\((\w+)\),?\s*(\d{4})", head)
    return (f"{match.group(1)} {match.group(2)}" if match else head.strip()), note.strip()


def load_papers():
    papers = []
    for path in sorted(META.glob("*.json")):
        for key, p in json.loads(path.read_text()).items():
            venue, note = short_venue(p.get("conference", ""))
            links = [(label, p.get(field)) for label, field in
                     [("Paper", "arxiv"), ("OpenReview", "openreview"), ("Code", "code"),
                      ("Project page", "website"), ("Video", "video")]]
            papers.append({
                "key": key,
                "id": slug(key),
                "title": p["title"],
                "authors": p["authors"],
                "people": [PERSON_ID[a] for a in p["authors"] if a in PERSON_ID],
                "venue": venue,
                "note": note,
                "when": datetime.strptime(p["date"], "%B %Y"),
                "links": [(label, url) for label, url in links if url],
            })
    return sorted(papers, key=lambda p: p["when"], reverse=True)


PAPERS = load_papers()

# ---------------------------------------------------------------- shared page parts

MARK = '<img src="media/logo.png" alt="" width="24" height="24">'  # the lab logo (images/logo.png, scaled down)

NAV = [("Publications", "publications.html"), ("People", "people.html")] + \
    ([(BLOG_LABEL, "blog.html")] if SHOW_BLOG else []) + [("Join", "join.html")]


def page(filename, title, description, body, scripts, site_header=True, current=None, kind="website", data=None):
    """A full page. `current` is the menu item to mark (defaults to this file); `data` is structured data for search engines."""
    current = current or filename
    url = SITE + ("" if filename == "index.html" else filename)
    nav = "\n      ".join(
        (f'<li><a href="{href}" aria-current="page">{label}<span class="nav-mark" aria-hidden="true"></span></a></li>'
         if href == current else f'<li><a href="{href}">{label}</a></li>')
        for label, href in NAV)
    ld = f'\n<script type="application/ld+json">\n{json.dumps(data, indent=1, ensure_ascii=False)}\n</script>' if data else ""
    tags = "\n".join(f'<script src="{src}"></script>' for src in scripts)
    header = f"""<header class="wrap top">
  <a class="brand" href="index.html" aria-label="AIRe Lab home">
    {MARK}
    AIRe Lab
  </a>
  <nav aria-label="Main">
    <ul>
      {nav}
    </ul>
  </nav>
</header>

"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.png" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
{'<link rel="alternate" type="application/rss+xml" title="AIRe Lab blog" href="feed.xml">' + chr(10) if SHOW_BLOG else ""}<meta property="og:type" content="{kind}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="AIRe Lab">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{SITE}media/group.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">{ld}
</head>
<body{' class="home-page"' if not site_header else ''}>

{header if site_header else ""}{body}

<footer class="wrap">
  <span>AIRe Lab, School of Computer Science, Carnegie Mellon University</span>
  <ul>
    <li><a href="mailto:{CONTACT}">Contact</a></li>
    <li><a href="https://github.com/CMU-AIRe">GitHub</a></li>
{'    <li><a href="feed.xml">Blog feed</a></li>' + chr(10) if SHOW_BLOG else ""}  </ul>
</footer>

{tags}
</body>
</html>
"""


# ---------------------------------------------------------------- home

MANIFEST_PATH = HERE / "manifest.json"
MANIFEST = json.loads(MANIFEST_PATH.read_text()) if MANIFEST_PATH.exists() else {"papers": {}, "people": {}}


def media_for(paper):
    """(kind, file, width, height, alt[, poster]) for a paper's figure, or None."""
    media = MEDIA.get(paper["key"])
    found = MANIFEST["papers"].get(paper["key"])
    if not media and found:
        media = ("image", found["file"], found["width"], found["height"], found.get("alt", ""))
    return media


def preview(paper):
    media = media_for(paper)
    if not media:
        return ""
    kind, file, width, height, alt = media[:5]
    if kind == "video":
        tag = (f'<video src="media/{file}" poster="media/{media[5]}" width="{width}" height="{height}" '
               f'muted loop playsinline preload="none" aria-label="{esc(alt)}"></video>')
    else:
        tag = f'<img src="media/{file}" width="{width}" height="{height}" alt="{esc(alt)}" loading="lazy">'
    return f'<div class="preview">{tag}</div>'


def venue_html(venue):
    """Venue with any distinction (Oral, Spotlight, an award) set apart so it can be highlighted."""
    m = re.match(r"(.*?)\s*\(((?:Oral|Spotlight|Outstanding|Best)[^)]*)\)\s*$", venue)
    if not m:
        return esc(venue)
    return f'{esc(m.group(1))} <span class="award">{esc(m.group(2))}</span>'


def title_html(title):
    """The short name before a colon is set heavier; a title without one is set heavier throughout."""
    head, colon, rest = title.partition(":")
    if colon and len(head) <= 40:
        return f"<strong>{esc(head)}</strong>:{esc(rest)}"
    return f'<strong class="whole">{esc(title)}</strong>'



def home_paper(p):
    """A row in the home page list. Selecting it opens a larger preview with the links."""
    links = "".join(f'<a href="{esc(url)}">{label}</a>' for label, url in p["links"])
    return f"""        <li data-paper="{p["id"]}" data-kind="{"preprints" if is_preprint(p) else "published"}" data-authors="{" ".join(p["people"])}">
          <a class="row" href="publications.html#{p["id"]}" aria-expanded="false" aria-controls="about-{p["id"]}"><span class="title">{title_html(p["title"])}</span><span class="venue">{venue_html(p["venue"])}</span></a>
          <div class="detail" id="about-{p["id"]}" inert><div>
            {preview(p)}
            <p class="authors">{esc(", ".join(p["authors"]))}</p>
            <div class="meta">{links}</div>
          </div></div>
        </li>"""


def post_badge(entry):
    return '<span class="post-new">New</span> ' if entry in NEW_POSTS else ""


def home_post(entry):
    url, title, byline, iso, _, summary, _ = entry
    post_id = "blog-" + slug(title)
    contributors = BLOG_TEAMS.get(byline, byline.split(", "))
    authors = " ".join(PERSON_ID[a] for a in contributors if a in PERSON_ID)
    date = datetime.strptime(iso[:7], "%Y-%m").strftime("%b %Y") if len(iso) >= 7 else iso
    return f"""        <li data-post="{post_id}" data-kind="blog" data-authors="{authors}" hidden>
          <a class="row" href="{esc(url)}" aria-expanded="false" aria-controls="about-{post_id}"><span class="title">{post_badge(entry)}{title_html(title)}</span><span class="venue">Blog · <time datetime="{iso}">{date}</time></span></a>
          <div class="detail" id="about-{post_id}" inert><div>
            <p class="summary">{esc(summary)}</p>
            <p class="authors">{esc(byline)}</p>
            <div class="meta"><a href="{esc(url)}">Read post</a></div>
          </div></div>
        </li>"""


def person_photo(name, photo, size):
    found = member_photo(photo) or member_photo((MANIFEST["people"].get(slug(name)) or {}).get("file"))
    if found:
        return f'<img src="media/{found}" alt="" width="{size}" height="{size}" loading="lazy">'
    parts = name.split()
    initials = parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")
    return f'<span class="initials" aria-hidden="true">{esc(initials.upper())}</span>'


def member_name(name):
    return esc(name) + (' <small class="advising">(co-advised)</small>' if name in CO_ADVISED else "")


def home():
    # Include posts in chronological order when a person is selected.
    work = [(p["when"].strftime("%Y-%m"), home_paper(p)) for p in PAPERS]
    blog_tab = ""
    if SHOW_BLOG:
        work.extend((entry[3], home_post(entry)) for entry in POSTS)
        blog_tab = f'<button type="button" data-show="blog" aria-pressed="false">{BLOG_LABEL}</button>'
    rows = "\n".join(row for _, row in sorted(work, key=lambda item: item[0], reverse=True))
    world = """
    <figure class="world" data-gridworld>
      <svg role="img" aria-label="An agent learning the shortest route through a small maze by Q-learning"></svg>
    </figure>""" if SHOW_GRIDWORLD else ""

    roster, group = [], None
    for g, name, _, _, _, photo in MEMBERS:
        if g != group:
            if group is not None:
                roster.append("        </div>")
            roster.append(f'        <div class="group"><h3>{esc(g)}</h3>')
            group = g
        roster.append(
            f'        <a class="person" href="people.html#{slug(name)}" data-person="{slug(name)}">'
            f'{person_photo(name, photo, 40)}<span>{member_name(name)}</span></a>')
    roster.append("        </div>")

    body = f"""<main class="wrap home" data-home>
  <div class="fold">
  <div class="top-band">
    <section class="intro" aria-labelledby="lab-name">
      <h1 id="lab-name">AIRe Lab @ CMU</h1>
      <p class="full-name">CMU Artificial Intelligence and Reinforcement Learning Lab</p>
      <p class="lede">We develop machines that act intelligently and autonomously in open-world scenarios, building reinforcement learning and sequential decision-making algorithms for AI systems in the intersection of language, robotics, software agents, science and engineering, and more.</p>{world}
    </section>
    <div class="photo-frame"><img class="group-photo" src="media/group.jpg" width="1200" height="900" alt="Members of the AIRe Lab around a long table at a group dinner"></div>
  </div>

  <section class="swarm" data-band data-band-plain aria-label="A swarm of dots learning its way through a maze"></section>
  <div class="fold-actions">
    <a class="jump" href="#work">Check out our work<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v9M3.5 7.5 8 12l4.5-4.5"/></svg></a>
    <button class="round-toggle" type="button" data-band-pause></button>
  </div>
  </div>
  <div class="lists" id="work">
    <section class="col people" aria-labelledby="people-head">
      <h2 class="col-head" id="people-head"><a href="people.html">People</a></h2>
      <div class="scroll">
        <div class="roster">
{chr(10).join(roster)}
        </div>
      </div>
    </section>

    <section class="col research" aria-label="Research">
      <div class="col-head">
        <div class="tabs" role="group" aria-label="Show">
          <button type="button" data-show="published" aria-pressed="true">Publications</button>
          <button type="button" data-show="preprints" aria-pressed="false">Preprints</button>
          {blog_tab}
        </div>
        <a class="all" href="publications.html">All papers</a>
      </div>
      <div class="scroll">
        <p class="empty-work" role="status" hidden></p>
        <ol class="papers">
{rows}
        </ol>
      </div>
    </section>
  </div>
</main>"""
    return page("index.html", "AIRe Lab",
                "The AIRe Lab at Carnegie Mellon University, led by Aviral Kumar, builds reinforcement learning "
                "and decision-making methods for language models, robots and software agents.",
                body, (["gridworld.js"] if SHOW_GRIDWORLD else []) + ["swarm.js", "home.js"], data=lab_data())


# ---------------------------------------------------------------- publications

def thumbnail(paper):
    """The paper's figure in a fixed frame; a quiet tile with its short name if there is no figure."""
    media = media_for(paper)
    if media:
        kind, file, width, height, alt = media[:5]
        file = media[5] if kind == "video" else file  # use the video's still frame here
        return f'<div class="thumb"><img src="media/{file}" alt="{esc(alt)}" loading="lazy"></div>'
    name = paper["title"].split(":")[0] if ":" in paper["title"][:40] else ""
    return f'<div class="thumb empty" aria-hidden="true"><span>{esc(name)}</span></div>'


def publications():
    blocks, year = [], None
    for p in PAPERS:
        if p["when"].year != year:
            if year is not None:
                blocks.append("  </ol>")
            year = p["when"].year
            blocks.append(f"  <h2>{year}</h2>\n  <ol class=\"pubs\">")
        target = next((url for label, url in p["links"] if label in ("OpenReview", "Project page")), None) or \
            next((url for _, url in p["links"]), None)
        title = f'<a href="{esc(target)}">{esc(p["title"])}</a>' if target else esc(p["title"])
        meta = [f"<span>{venue_html(p['venue'])}</span>"] + ([f"<span>{esc(p['note'])}</span>"] if p["note"] else []) + \
               [f'<a href="{esc(url)}">{label}</a>' for label, url in p["links"]]
        blocks.append(
            f'    <li id="{p["id"]}">\n'
            f'      {thumbnail(p)}\n'
            f'      <div>\n'
            f'        <h3>{title}</h3>\n'
            f'        <p class="authors">{esc(", ".join(p["authors"]))}</p>\n'
            f'        <div class="meta">{"".join(meta)}</div>\n'
            f'      </div>\n'
            f'    </li>')
    blocks.append("  </ol>")
    body = f"""<main class="wrap page">
  <h1>Publications</h1>
{chr(10).join(blocks)}
</main>"""
    return page("publications.html", "AIRe Publications",
                "Papers from the AIRe Lab at Carnegie Mellon University on reinforcement learning, "
                "language model agents and robot learning.", body, [], data={
                    "@context": "https://schema.org", "@type": "CollectionPage", "name": "AIRe Lab publications",
                    "url": SITE + "publications.html", "hasPart": [scholarly(p) for p in PAPERS]})


# ---------------------------------------------------------------- people

def papers_of(pid):
    return [p for p in PAPERS if pid in p["people"]]


def people():
    blocks, group = [], None
    for g, name, role, note, url, photo in MEMBERS:
        if g != group:
            if group is not None:
                blocks.append("  </ul>")
            blocks.append(f"  <h2>{esc(g)}</h2>\n  <ul class=\"members\">")
            group = g
        pid = slug(name)
        blocks.append(
            f'    <li id="{pid}">\n'
            f'      {person_photo(name, photo, 84)}\n'
            f'      <div>\n'
            f'        <h3><a href="{esc(url)}">{member_name(name)}</a></h3>\n'
            + (f'        <p class="role">{esc(role)}</p>\n' if role else "")
            + (f'        <p>{esc(note)}</p>\n' if note else "") +
            f'      </div>\n'
            f'    </li>')
    blocks.append("  </ul>")

    body = f"""<main class="wrap page">
  <h1>People</h1>
{chr(10).join(blocks)}
</main>"""
    return page("people.html", "AIRe People",
                "Faculty, students, affiliated researchers, collaborators and alumni of the AIRe Lab at Carnegie Mellon University.", body, [], data=lab_data())


# ---------------------------------------------------------------- structured data for search engines

def lab_data():
    return {
        "@context": "https://schema.org",
        "@type": "ResearchOrganization",
        "name": "AIRe Lab",
        "alternateName": "CMU Artificial Intelligence and Reinforcement Learning Lab",
        "url": SITE,
        "logo": SITE + "apple-touch-icon.png",
        "image": SITE + "media/group.jpg",
        "email": CONTACT,
        "sameAs": ["https://github.com/CMU-AIRe"],
        "parentOrganization": {"@type": "CollegeOrUniversity", "name": "Carnegie Mellon University", "url": "https://www.cmu.edu/"},
        "founder": {"@type": "Person", "name": "Aviral Kumar", "url": "https://aviralkumar2907.github.io/",
                    "jobTitle": "Assistant Professor", "affiliation": "Carnegie Mellon University"},
        "member": [{"@type": "Person", "name": name, "url": url} for g, name, _, _, url, _ in MEMBERS if g != "Alumni"],
    }


def scholarly(p):
    url = next((u for label, u in p["links"] if label == "Paper"), None) or \
        next((u for _, u in p["links"]), SITE + "publications.html#" + p["id"])
    return {"@type": "ScholarlyArticle", "headline": p["title"], "url": url,
            "datePublished": p["when"].strftime("%Y-%m"),
            "author": [{"@type": "Person", "name": a} for a in p["authors"]],
            "publisher": p["venue"]}


# ---------------------------------------------------------------- blog

def blog_item(entry):
    file, title, author, iso, shown, summary, _ = entry
    source = " · CMU MLD Blog" if file.startswith("https://blog.ml.cmu.edu/") else ""
    return f"""    <li>
      <h2><a href="{esc(file)}"><span>{post_badge(entry)}{esc(title)}</span></a></h2>
      <p class="meta"><span><time datetime="{iso}">{esc(shown)}</time>{source}</span> <span>{esc(author)}</span></p>
      <p>{esc(summary)}</p>
    </li>"""


def blog():
    items = "\n".join(blog_item(entry) for entry in POSTS)
    body = f"""<main class="wrap page">
  <h1>{BLOG_LABEL}</h1>
  <ol class="posts">
{items}
  </ol>
</main>"""
    return page("blog.html", f"AIRe {BLOG_LABEL}",
                "Posts from the AIRe Lab at Carnegie Mellon University about reinforcement learning research.", body, [])


def post(entry):
    file, title, author, iso, shown, summary, content = entry
    text = (HERE / "content" / content).read_text()

    # Give each section heading an anchor, and list them as the post's contents.
    toc = []
    def anchor(m):
        level, inner = m.group(1), m.group(2)
        hid = slug(re.sub(r"<[^>]+>", "", html.unescape(inner)))
        toc.append((level, hid, inner))
        return f'<h{level} id="{hid}">{inner}</h{level}>'
    text = re.sub(r"<h([23])>(.*?)</h\1>", anchor, text)
    # The opening paragraph reads as an introduction.
    text = text.replace("<p>", '<p class="opening">', 1)
    # Everything before the first section heading is the introduction.
    toc.insert(0, ("2", "top", "Introduction"))
    words = len(re.sub(r"<[^>]+>", " ", text).split())
    contents = "\n".join(f'        <li class="l{level}"><a href="#{hid}">{inner}</a></li>' for level, hid, inner in toc)

    body = f"""<main class="wrap page post-page">
  <header class="post-head" id="top">
    <p class="crumb"><a href="blog.html">{BLOG_LABEL}</a></p>
    <h1>{esc(title)}</h1>
    <p class="meta"><span>{esc(author)}</span> <time datetime="{iso}">{shown}</time> <span>{round(words / 230)} minute read</span></p>
  </header>
  <div class="post-body">
    <nav class="toc" aria-label="Contents">
      <p>Contents</p>
      <ol>
{contents}
      </ol>
    </nav>
    <article class="prose">
{text}    </article>
  </div>
</main>"""
    return page(file, "AIRe Blog", summary, body, ["post.js"], current="blog.html", kind="article", data={
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": title,
        "author": {"@type": "Person", "name": author}, "datePublished": iso,
        "publisher": {"@type": "ResearchOrganization", "name": "AIRe Lab", "url": SITE},
        "mainEntityOfPage": SITE + file, "description": summary, "wordCount": words})


def feed():
    items = []
    for file, title, author, iso, _, summary, _ in POSTS:
        link = esc(urljoin(SITE, file))
        # RSS dates require a day. Some authors only give a month or year.
        date = ""
        if len(iso) == 10:
            stamp = datetime.strptime(iso, "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 GMT")
            date = f"    <pubDate>{stamp}</pubDate>\n"
        items.append(f"""  <item>
    <title>{esc(title)}</title>
    <link>{link}</link>
    <guid>{link}</guid>
{date}    <description>{esc(author)} — {esc(summary)}</description>
  </item>
""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
  <title>AIRe Lab blog</title>
  <link>{SITE}blog.html</link>
  <description>Posts from the AIRe Lab at Carnegie Mellon University.</description>
  <language>en</language>
{"".join(items)}</channel>
</rss>
"""


# ---------------------------------------------------------------- join

def join():
    body = f"""<main class="wrap page">
  <article class="post">
    <h1>Join us</h1>
    <div class="prose">
      <h2>PhD researchers</h2>
      <p>We generally recruit self-motivated and talented students working in AI, decision-making and reinforcement learning every year. If you are a prospective PhD student, thank you for your interest! Please apply through the CMU School of Computer Science PhD programs (Machine Learning, Computer Science, Robotics). The lab can recruit students from all of these programs, with a slight preference towards CS and ML.</p>
      <p><strong>Please do not email Aviral or current students before admissions, since decisions are made at the department level by a committee.</strong></p>
      <p><em>If you are <strong>already</strong> admitted to a CMU PhD program and want to explore working in the lab, please <a href="mailto:{CONTACT}">email Aviral</a> with your resume and a short description of your interests.</em></p>
      <h2>MS and undergraduate researchers</h2>
      <p>If you are a current MS or undergraduate student in SCS at CMU and are interested in getting involved in our research, please apply to the lab using <a href="https://forms.gle/MHTkMnqS6vPvGVuT7">this form</a> (it requires a CMU login). We periodically update the form and check responses. We recruit undergraduate researchers at all class levels, though a background in AI and machine learning, as well as excellent grades, are preferred. We typically interview new undergraduate and MS researchers at the beginning of the semester, but we might also interview students at other times.</p>
      <h2>Visitors and postdocs</h2>
      <p>If you are not a current CMU student, chances are that at least in academic year 2024–2025, we will likely not be able to support you for in-person visits. However, we might be able to support some remote collaborations. If you are interested in this option, please <a href="mailto:{CONTACT}">email Prof. Kumar</a> with what you are interested in and a rough background. We are not hiring postdoctoral fellows at this time.</p>
    </div>
  </article>
</main>"""
    return page("join.html", "AIRe Join Us",
                "How to join the AIRe Lab at Carnegie Mellon University as a PhD student, MS or undergraduate researcher, or visitor.",
                body, [])


# ---------------------------------------------------------------- files for search engines and browsers

def sitemap():
    pages = ["", "publications.html", "people.html", "join.html"]
    if SHOW_BLOG:
        pages += ["blog.html"] + [p[0] for p in LOCAL_POSTS]
    urls = "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in pages)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def robots():
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n"


# ---------------------------------------------------------------- old addresses

# Pages of the previous site, and where each one now lives.
MOVED = {"pages/people.html": "people.html", "pages/publications.html": "publications.html",
         "pages/join_us.html": "join.html", "pages/research.html": ""}


def redirect(target):
    url = SITE + target
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>AIRe Lab</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url=../{target}">
</head>
<body><p>This page has moved to <a href="../{target}">{url}</a>.</p></body>
</html>
"""


if __name__ == "__main__":
    outputs = [("index.html", home), ("publications.html", publications), ("people.html", people),
               ("join.html", join), ("sitemap.xml", sitemap),
               ("robots.txt", robots)]
    if SHOW_BLOG:
        outputs += [("blog.html", blog), ("feed.xml", feed)]
        outputs += [(entry[0], lambda entry=entry: post(entry)) for entry in LOCAL_POSTS]
    outputs += [(old, lambda new=new: redirect(new)) for old, new in MOVED.items()]
    (OUT / "pages").mkdir(exist_ok=True)
    for name, build in outputs:
        (OUT / name).write_text(build())
        print("wrote", name)
    print(len(PAPERS), "papers;", sum(1 for _, n, *_ in MEMBERS if papers_of(slug(n))), "of", len(MEMBERS), "members have papers listed")
