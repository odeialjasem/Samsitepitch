"""What's ready to send? One line per demo, most urgent first.

  python3 tools/status.py

Reads each facts.json, the last QA result (.qa.json), the newest tools/samples/emails-*.json, and .leads.json:
n8n's outreach_leads as [{slug, status, follow_up_on, follow_ups_sent}], which Claude refreshes. Both dot files are git-ignored.
"""
import datetime, json, re
from check_facts import ROOT
from lint_email import check
from qa import RESULTS, page_hash

FREEMAIL = re.compile(r"@(yahoo|ymail|rocketmail|hotmail|outlook|live|msn|aol|icloud|me|btinternet|btconnect|sky|talktalk|virginmedia|ntlworld)\.", re.I)
CLOSED = {"do_not_contact", "no_response", "bounced", "skipped_not_ltd", "won", "lost"}


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def next_step(f, facts, qa, email, lead, today):
    """(sort order, what to do next)"""
    status = (lead.get("status") or "").lower()
    if status in CLOSED:
        return 9, "Nothing: " + status
    if status == "replied":
        return 0, "ANSWER THEIR REPLY"
    if status == "sent":
        if int(lead.get("follow_ups_sent") or 0):
            return 8, "Wait: follow-up already sent"
        due = lead.get("follow_up_on") or ""
        return (1, "FOLLOW UP NOW, once approved") if due and due <= today else (5, f"Follow up on {due}")
    if status == "follow_up_draft":
        return 1, "Approve the follow-up"
    if status == "send_failed":
        return 1, "Sending failed: read the notes"
    todo = []
    if not f.get("company_number"):
        todo.append("check Companies House")
    if facts != "ok":
        todo.append("source the claims")
    if qa != "ok":
        todo.append("run qa.py")
    if FREEMAIL.search(f.get("email") or "") or not f.get("email"):
        return 6, "Not an email lead: phone or post" + ("; " + ", ".join(todo) if todo else "")
    if email != "ok":
        todo.append("write the email" if email == "none" else "fix the email")
    if todo:
        return 4, "Fix: " + ", ".join(todo)
    return 2, "SEND, once approved"


def main():
    today = datetime.date.today().isoformat()
    qa_results = load(RESULTS, {})
    leads_file = ROOT / ".leads.json"
    leads = {r["slug"]: r for r in load(leads_file, [])}
    batches = sorted((ROOT / "tools" / "samples").glob("emails-*.json"))
    mails = {m["slug"]: m for m in load(batches[-1], [])} if batches else {}
    rows = []
    for path in sorted((ROOT / "demo").glob("*/facts.json")):
        f, slug = json.loads(path.read_text()), path.parent.name
        facts = "ok" if all(c.get("source") for c in f.get("claims") or []) else "unsourced"
        q = qa_results.get(slug)
        qa = "not run" if not q else "changed" if q["hash"] != page_hash(slug) else "ok" if q["ok"] else "FAIL"
        email = "none" if slug not in mails else "FAIL" if check(mails[slug], set())[0] else "ok"
        lead = leads.get(slug, {})
        order, step = next_step(f, facts, qa, email, lead, today)
        if order == 2 and not leads_file.exists():
            step = "Ready, but check n8n: it may already have been sent"
        rows.append((order, f.get("name") or slug, f.get("design") or "older", facts, qa, email, lead.get("status") or "not sent", step))
    head = ("Business", "Design", "Facts", "Page", "Email", "Lead", "Next step")
    table = [head] + [r[1:] for r in sorted(rows)]
    widths = [min(34, max(len(r[i]) for r in table)) for i in range(len(head))]
    for r in table:
        print("  ".join(c[:w].ljust(w) for c, w in zip(r[:-1], widths)) + "  " + r[-1])
    if leads_file.exists():
        saved = datetime.datetime.fromtimestamp(leads_file.stat().st_mtime)
        print(f"\nLead statuses copied from n8n on {saved:%d %b at %H:%M}. Ask Claude to refresh them if that's old.")
    else:
        print("\nNo .leads.json, so nothing shows as sent. Ask Claude to copy the statuses from n8n first.")


if __name__ == "__main__":
    main()
