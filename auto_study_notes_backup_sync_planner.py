"""Plan syncing study notes between laptop and cloud (simulation)."""
import hashlib
from dataclasses import dataclass
from collections import Counter

def checksum(text): return hashlib.sha256(text.encode()).hexdigest()[:10]

@dataclass
class Note:
    path:str; content:str; modified:str
    @property
    def size_kb(self): return max(1,len(self.content)//100)
    @property
    def hash(self): return checksum(self.content)

def diff(local,cloud):
    actions=[]
    for path in sorted(set(local)|set(cloud)):
        l,c=local.get(path),cloud.get(path)
        if l and not c: actions.append((path,"UPLOAD_NEW",l.size_kb))
        elif c and not l: actions.append((path,"DOWNLOAD_NEW",c.size_kb))
        elif l.hash==c.hash: actions.append((path,"IN_SYNC",0))
        elif l.modified>c.modified: actions.append((path,"UPLOAD_CHANGED",l.size_kb))
        elif c.modified>l.modified: actions.append((path,"DOWNLOAD_CHANGED",c.size_kb))
        else: actions.append((path,"CONFLICT_KEEP_BOTH",l.size_kb+c.size_kb))
    return actions

def retention_plan(weeks=6):
    plan=[]
    for w in range(1,weeks+1):
        keep="monthly-archive" if w%4==0 else "weekly" if w%2==0 else "daily-rotate"
        plan.append((f"Week {w}",keep))
    return plan

def demo():
    local={n.path:n for n in [
      Note("physics/ch5.md","Optics formulas "*40,"2026-12-20"),
      Note("maths/trig.md","Trig identities "*30,"2026-12-21"),
      Note("chem/organic.md","Reactions v2 "*35,"2026-12-21"),
      Note("english/essay.md","Essay draft "*20,"2026-12-19")]}
    cloud={n.path:n for n in [
      Note("physics/ch5.md","Optics formulas "*40,"2026-12-20"),
      Note("chem/organic.md","Reactions v1 "*35,"2026-12-18"),
      Note("history/mughal.md","Mughal timeline "*25,"2026-12-15"),
      Note("english/essay.md","Essay edited on phone "*20,"2026-12-19")]}
    return local,cloud

def main():
    print("=== Auto Study Notes Backup Sync Planner ===")
    local,cloud=demo(); actions=diff(local,cloud)
    counts=Counter(a for _,a,_ in actions); transfer=0
    for path,action,kb in actions:
        transfer+=kb; print(f"{action:20} {path:24} {kb} KB")
    print("\nAction counts:",dict(counts))
    print("Transfer estimate:",transfer,"KB")
    conflicts=[p for p,a,_ in actions if a.startswith("CONFLICT")]
    print("Conflicts needing manual merge:",conflicts or "none")
    print("\n3-2-1 rule: 3 copies, 2 media types, 1 offsite (cloud).")
    for week,keep in retention_plan(): print(f"  {week}: {keep}")
    print("Next backup: tonight 21:00, verify checksums after upload.")
def subject_sizes(notes):
    sizes={}
    for note in notes.values():
        subject=note.path.split("/")[0]
        sizes[subject]=sizes.get(subject,0)+note.size_kb
    return sorted(sizes.items(),key=lambda kv:-kv[1])

def backup_checklist(actions):
    steps=["Verify checksums after transfer","Keep conflict copies until merged"]
    if any(a=="UPLOAD_NEW" for _,a,_ in actions): steps.append("Confirm new notes open on phone")
    if any(a.startswith("DOWNLOAD") for _,a,_ in actions): steps.append("Review downloaded edits before class")
    return steps

def extra_report():
    local,cloud=demo(); actions=diff(local,cloud)
    print("\n--- Extra: notes by subject (KB) ---")
    print(" local:",subject_sizes(local)); print(" cloud:",subject_sizes(cloud))
    for step in backup_checklist(actions): print(" checklist:",step)


def worked_example():
    """One extra worked example plus design takeaways."""
    print("\n--- Worked example ---")
    try:
        result = checksum('physics notes')
    except Exception as exc:  # demo safety net
        result = f"example unavailable: {exc}"
    print(" result:", result)
    takeaways = [
        "Checksums detect silent file corruption",
        "Conflicts keep both copies for merging",
        "3-2-1 protects against device and cloud loss",
    ]
    for i, note in enumerate(takeaways, 1):
        print(f" takeaway {i}: {note}")
    print("Extension idea: swap the seeded demo data for real input")
    print("while keeping the same core functions unchanged.")

if __name__=="__main__":
    main()
    extra_report()
    worked_example()
