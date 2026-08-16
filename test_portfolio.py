import os
import re
from html.parser import HTMLParser
import urllib.parse

PORTFOLIO_DIR = r"C:\Users\Harshit Mandil\.gemini\antigravity\scratch\portfolio-website"
PAGES = ["index.html", "about.html", "projects.html", "contact.html"]

class PortfolioParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.headings = [] # (tag, text, line)
        self.images = [] # (src, alt, line)
        self.links = [] # (href, text, line)
        self.labels = [] # (for, text)
        self.inputs = [] # (id, name, type, required, minlength, aria-describedby, line)
        self.buttons = [] # (text, type, aria-label, line)
        self.title = None
        self.meta_tags = [] # (name, property, content)
        self.canonical = None
        self.json_ld = []
        self.skip_link = None
        self.main_id = None
        self.semantic_counts = {}
        
        self.current_tag = None
        self.text_buffer = ""
        self.in_title = False
        self.in_json_ld = False
        self.json_ld_buffer = ""

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)
        self.tags.append((tag, attrs_dict, self.getpos()))
        self.semantic_counts[tag] = self.semantic_counts.get(tag, 0) + 1

        if tag in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            self.current_tag = tag
            self.text_buffer = ""
        elif tag == "title":
            self.in_title = True
            self.text_buffer = ""
        elif tag == "script" and attrs_dict.get("type") == "application/ld+json":
            self.in_json_ld = True
            self.json_ld_buffer = ""
        elif tag == "img":
            self.images.append((attrs_dict.get("src"), attrs_dict.get("alt"), self.getpos()[0]))
        elif tag == "a":
            href = attrs_dict.get("href")
            cls = attrs_dict.get("class", "")
            if "skip-link" in cls or href == "#main-content":
                self.skip_link = href
            self.current_tag = "a"
            self.text_buffer = ""
            self.current_link_attrs = attrs_dict
        elif tag == "main":
            self.main_id = attrs_dict.get("id")
        elif tag == "label":
            self.labels.append((attrs_dict.get("for"), attrs_dict))
        elif tag in ["input", "textarea", "select"]:
            self.inputs.append((
                tag,
                attrs_dict.get("id"),
                attrs_dict.get("name"),
                attrs_dict.get("type", "text" if tag == "input" else tag),
                "required" in attrs_dict,
                attrs_dict.get("minlength"),
                attrs_dict.get("aria-describedby"),
                self.getpos()[0]
            ))
        elif tag == "button":
            self.current_tag = "button"
            self.text_buffer = ""
            self.current_button_attrs = attrs_dict
        elif tag == "meta":
            self.meta_tags.append(attrs_dict)
        elif tag == "link" and attrs_dict.get("rel") == "canonical":
            self.canonical = attrs_dict.get("href")

    def handle_endtag(self, tag):
        if tag in ["h1", "h2", "h3", "h4", "h5", "h6"]:
            self.headings.append((tag, self.text_buffer.strip()))
            self.current_tag = None
        elif tag == "title":
            self.title = self.text_buffer.strip()
            self.in_title = False
        elif tag == "script" and self.in_json_ld:
            self.json_ld.append(self.json_ld_buffer.strip())
            self.in_json_ld = False
        elif tag == "a" and self.current_tag == "a":
            href = self.current_link_attrs.get("href")
            aria_label = self.current_link_attrs.get("aria-label")
            link_text = self.text_buffer.strip() or aria_label or ""
            self.links.append((href, link_text, self.current_link_attrs))
            self.current_tag = None
        elif tag == "button" and self.current_tag == "button":
            aria_label = self.current_button_attrs.get("aria-label")
            btn_text = self.text_buffer.strip() or aria_label or ""
            self.buttons.append((btn_text, self.current_button_attrs))
            self.current_tag = None

    def handle_data(self, data):
        if self.current_tag in ["h1", "h2", "h3", "h4", "h5", "h6", "a", "button"] or self.in_title:
            self.text_buffer += data
        elif self.in_json_ld:
            self.json_ld_buffer += data

def run_tests():
    print("==================================================")
    print("PORTFOLIO COMPREHENSIVE VERIFICATION AUDIT")
    print("==================================================")

    titles = {}
    descriptions = {}
    all_passed = True

    for page_name in PAGES:
        page_path = os.path.join(PORTFOLIO_DIR, page_name)
        print(f"\n>>> Auditing Page: {page_name}")
        if not os.path.exists(page_path):
            print(f"  [FAIL] File missing: {page_path}")
            all_passed = False
            continue

        with open(page_path, "r", encoding="utf-8") as f:
            content = f.read()

        parser = PortfolioParser()
        parser.feed(content)

        # 1. Title verification
        if not parser.title:
            print("  [FAIL] Missing <title> tag")
            all_passed = False
        elif parser.title in titles.values():
            print(f"  [FAIL] Duplicate <title>: '{parser.title}'")
            all_passed = False
        else:
            titles[page_name] = parser.title
            print(f"  [PASS] Title: '{parser.title}'")

        # 2. Meta Description verification
        desc = next((m.get("content") for m in parser.meta_tags if m.get("name") == "description"), None)
        if not desc:
            print("  [FAIL] Missing meta description")
            all_passed = False
        elif desc in descriptions.values():
            print(f"  [FAIL] Duplicate meta description")
            all_passed = False
        else:
            descriptions[page_name] = desc
            print(f"  [PASS] Meta description: '{desc[:60]}...'")

        # 3. Canonical URL
        if parser.canonical:
            print(f"  [PASS] Canonical link present: {parser.canonical}")
        else:
            print("  [WARN] Canonical link missing")

        # 4. OpenGraph and Twitter Meta
        og_title = next((m.get("content") for m in parser.meta_tags if m.get("property") == "og:title"), None)
        og_img = next((m.get("content") for m in parser.meta_tags if m.get("property") == "og:image"), None)
        tw_card = next((m.get("content") for m in parser.meta_tags if m.get("name") == "twitter:card"), None)
        if og_title and og_img and tw_card:
            print("  [PASS] OpenGraph & Twitter metadata present")
        else:
            print(f"  [FAIL] Incomplete OG/Twitter metadata: og_title={bool(og_title)}, og_img={bool(og_img)}, tw_card={bool(tw_card)}")
            all_passed = False

        # 5. JSON-LD structured data
        if parser.json_ld:
            print(f"  [PASS] JSON-LD schema detected ({len(parser.json_ld)} block)")
        else:
            print("  [WARN] No JSON-LD schema found")

        # 6. Skip link and Main ID
        if parser.skip_link == "#main-content" and parser.main_id == "main-content":
            print("  [PASS] Accessible Skip Link points to #main-content")
        else:
            print(f"  [FAIL] Skip link issue: skip_link={parser.skip_link}, main_id={parser.main_id}")
            all_passed = False

        # 7. Single H1 verification
        h1s = [h for h in parser.headings if h[0] == "h1"]
        if len(h1s) == 1:
            print(f"  [PASS] Exactly one logical H1: '{h1s[0][1]}'")
        else:
            print(f"  [FAIL] Found {len(h1s)} H1 elements: {h1s}")
            all_passed = False

        # 8. Heading Hierarchy check (no level skipping like h1 -> h3)
        prev_level = 0
        hierarchy_ok = True
        for tag, text in parser.headings:
            level = int(tag[1])
            if prev_level > 0 and level > prev_level + 1:
                print(f"  [FAIL] Heading level jumped from h{prev_level} to h{level} ('{text}')")
                hierarchy_ok = False
                all_passed = False
            prev_level = level
        if hierarchy_ok:
            print(f"  [PASS] Heading hierarchy valid across {len(parser.headings)} headings")

        # 9. Semantic HTML5 elements count
        core_semantics = ["header", "nav", "main", "section", "article", "footer"]
        missing_semantics = [s for s in core_semantics if parser.semantic_counts.get(s, 0) == 0]
        if not missing_semantics:
            print(f"  [PASS] Semantic HTML5 used: header={parser.semantic_counts.get('header')}, nav={parser.semantic_counts.get('nav')}, main={parser.semantic_counts.get('main')}, section={parser.semantic_counts.get('section')}, article={parser.semantic_counts.get('article', 0)}, aside={parser.semantic_counts.get('aside', 0)}, footer={parser.semantic_counts.get('footer')}")
        else:
            print(f"  [WARN] Missing semantics: {missing_semantics}")

        # 10. Images check (alt attribute and physical file existence)
        imgs_ok = True
        for src, alt, line in parser.images:
            if alt is None:
                print(f"  [FAIL] Image missing alt attribute at line {line}: {src}")
                imgs_ok = False
                all_passed = False
            
            # Check relative file existence
            if src and not src.startswith("http"):
                clean_src = src.split("?")[0].split("#")[0]
                img_path = os.path.join(PORTFOLIO_DIR, clean_src.replace("/", os.sep))
                if not os.path.exists(img_path) or os.path.getsize(img_path) == 0:
                    print(f"  [FAIL] Broken image reference: {src} -> {img_path}")
                    imgs_ok = False
                    all_passed = False
        if imgs_ok:
            print(f"  [PASS] All {len(parser.images)} images have alt text and exist on disk")

        # 11. Links check (no empty href, local links exist)
        links_ok = True
        for href, text, attrs in parser.links:
            if not href or href.strip() == "":
                print(f"  [FAIL] Link with empty href: text='{text}'")
                links_ok = False
                all_passed = False
            elif href.endswith(".html"):
                target_file = os.path.join(PORTFOLIO_DIR, href.split("#")[0])
                if not os.path.exists(target_file):
                    print(f"  [FAIL] Broken internal link: {href}")
                    links_ok = False
                    all_passed = False
            if not text.strip():
                print(f"  [FAIL] Link without accessible text or aria-label: href='{href}'")
                links_ok = False
                all_passed = False
        if links_ok:
            print(f"  [PASS] All {len(parser.links)} links have valid destinations and accessible descriptions")

        # 12. Form check on contact.html
        if page_name == "contact.html":
            form_ok = True
            label_fors = {l[0] for l in parser.labels if l[0]}
            input_ids = {inp[1] for inp in parser.inputs if inp[1]}
            
            # Check that every input has an associated label
            for tag, inp_id, name, inp_type, required, minlength, aria_desc, line in parser.inputs:
                if not inp_id or inp_id not in label_fors:
                    print(f"  [FAIL] Input #{inp_id} (type={inp_type}, line={line}) lacks associated <label for='{inp_id}'>")
                    form_ok = False
                    all_passed = False
                if required and not aria_desc:
                    print(f"  [WARN] Required input #{inp_id} has no aria-describedby for error/hint")
            
            if form_ok:
                print(f"  [PASS] Contact form contains {len(parser.inputs)} inputs, all with matched <label for> associations and validation attributes")

    print("\n==================================================")
    if all_passed:
        print(">>> ALL DOM & SEMANTIC TESTS PASSED SUCCESSFULLY! <<<")
    else:
        print(">>> SOME AUDIT CHECKS FAILED - SEE ABOVE <<<")
    print("==================================================")

if __name__ == "__main__":
    run_tests()
