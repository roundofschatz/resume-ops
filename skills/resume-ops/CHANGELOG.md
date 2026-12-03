# Changelog

Every change to a rule bumps the version and adds a line here, the same day. A version number covers one state of the rules, never two.

## 2.8.6 (2026-12-02)

Found by the first live build on 2.8.5, against a real capabilities register. One of these was a regression in a published release: passing `--record` at the file the reader was built for gave five hard FAILs, every one of them false, where the same page with no record gave none. The documented usage made the page worse than leaving it off.

**The record**
- **A register holds more than one table, and only one of them holds roles.** 2.8.4 took any cell that read like a job title, with no test of which table its row belonged to. On a real register that accepted 37 cells where 13 were titles: the index of the work has Description, Outcome and Sources columns, and a Windows file path and a GitHub URL got in alongside the prose. Their nouns then became role nouns the page was measured against: "idea", "workshop", "positioning", "product", "executive", so ordinary bullets failed for naming a "business idea" or a "turning workshop". The reader now finds the table's header row and reads only the column the header names: `Title`, `Role` or `Position`. A table that names no such column gives nothing, which is how an index of the work stays out. The header decides, not the look of the cell, so a one-word title with no role word in it ("Owner") is read where the old word-list test dropped it. The report still prints every title it read, which is where a surplus one shows, and the message for a record it could not read now says what shape to write.
- What worked in 2.8.4 still works: all 13 roles rows were read, the silent fallback never fired, and "Communication Strategist (an internship)" matched.

**The page**
- **A bullet describes the work, the same as the summary.** The rule since 2.8.4 is that a role phrase is read only where a word puts it forward as a position, and the gate reached the summary and not the bullets. So one sentence passed in the summary and failed as a bullet. Prose about the work is now read the same way wherever it sits, which is what lets a bullet name a colleague's job ("partnered with the brand director", "briefed the plant manager") without claiming it. The title line and the earlier-career line are not prose about the work: they name positions outright, and both are still read whole against the record.
- **A role word in front of a noun modifies it and claims nothing.** "The county open space's executive team" names a team, so the head of the phrase is "team". The same for a group noun or a rank: "moved up to the lead position" names no post. And a role word in front of another role word is read with it, never on its own, or "senior lead engineer" would fail as "senior lead".
- **The Skills line's one rendered line is now checked.** The rule said one line and nothing enforced it: `build_resume.py` refuses a second para block, not a line that wraps. On a real page a Skills line wrapped to three, so the block cost six lines of page one where the rule had promised four. `widow_check.py` fails it now, and the cost in `references/document.md` is stated the way it behaves: four lines held to one rendered line, and another for every line it wraps to.

**The other checks**
- **A certification is proven by the credential, never by the topic.** A change-management certification scored LIKELY because "change management" sat in a bullet and in the Skills line, while the candidate's record said plainly that no such credential exists. The header already said the status is a word-overlap guess, but a credential is the one requirement where a topic match does active harm: it marks a real gap as covered, and a gap is meant to stay off the page and go in the brief. `requirement_check.py` now reads a certification against Certifications and Education only, and says so in the note. Where the posting accepts equivalent experience and the work is on the page, it says WEAK and that the credential itself is still missing.
- `build_resume.py`'s own source-format example still put Skills after Education, so the first thing a reader of that file copied was the pre-2.8.4 order.
- The headline rule forbids claiming a level the candidate has not reached, and then offered "AI Enablement Leader" as its example of a good headline, which claims exactly that for anyone who has not led. The example now teaches the rule instead of breaking it: "AI Enablement Strategist" is honest for someone whose titles run to strategist, and "AI Enablement Leader" is not, for that same person.

## 2.8.5 (2026-12-02)

Two rules from 2.8.4 were wrong, both caught by the owner reading them the same day.

- **Whose job a title is comes from the verb, never from "the".** 2.8.4 skipped any role phrase behind a determiner, on the reasoning that "the" points at one particular person. It does not: "worked as the operations lead for Cedarline Freight" is the candidate's own job, and 2.8.4 let it through unread. Determiners are now looked past, and the verb decides. "Worked as", "hired as", "promoted to" and "moved up to" name the candidate's position, so the record is read. "Reports to", "briefed" and "presented to" name somebody else's, so the phrase is left alone. In a promotion track, where the nearest word is the role before it ("from warehouse associate to receiving lead"), the sentence's own verb decides. This holds in a bullet as well as in the summary: a line may say who the candidate reported to.
- **The headline is a role title, and it is the one that may flex.** 2.8.4 called it a description that must not look like a title the candidate never held, which is backwards. Every other title on the page is the record's, as held; the headline names what the candidate does now, in the market's words, which is either a generalization of the capability they work at today ("AI Enablement Leader") or the posting's own title language where that is honest. So it is never read against the record. What it may not do is claim a level or a scope the candidate has not reached (`references/document.md`, Contact block).

Nothing else changes. The summary still reads a phrase only where a word puts it forward as a position, Experience still holds every title to the record, and the Skills line stays between the Summary and Experience.

## 2.8.4 (2026-12-02)

Found by running 2.8.3 against a real candidate's own files, which is where the title check met a record it could not read and a summary written the way people write summaries.

**The record**
- `record_roles` read one shape, `Title | dates`, and a record written as a pipe table with the dates in the first cell gave it nothing. It now reads a table row too, and takes the cell that reads as a job title, using the same test that settles a two-line entry (`_docx.looks_like_title`), so a date cell, a place cell, a company cell and an id cell are all passed over and no column position is assumed. A trailing aside comes off: "Communication Strategist (an internship)" is the title "Communication Strategist". Every cell that reads as a title is kept, because an extra one only widens what the page may say, where a missed one fails a true title.
- When a record gives up no titles, the check used to fall back to the page's own roles in silence, so a record it could not read looked exactly like a resume with a bad title and every finding pointed at the wrong thing. `draft_review.py` now says which titles it read, and where it read them, before the first finding, and says in plain words when the record gave none and the page stood in instead.

**The summary**
- The owner's ruling: everything in the summary is a descriptor, and the exact titles live in Experience. "Brand and creative strategist with 16 years building brands from customer research" is honest for a Director of Creative Strategy, because it says what the work was. 2.8.3 failed that line, and the exemption it had, for the summary's opening phrase only, is gone.
- Descriptor cannot be the whole rule, because the defect 2.8.3 fixed was in a summary. So a descriptor may say what the work was, and may not take the shape of a job title for a role the candidate did not hold. The line is a word: the moment one puts the phrase forward as a position ("as a warehouse lead", "moved up to receiving lead", "promoted to shift supervisor"), the record is its only source. Everywhere else in the summary and the headline, a role phrase is a description and passes.
- In the summary every role word counts, whether or not a title of theirs ends on it, so "moved up to receiving lead" fails even for a candidate who never held a Lead role. In Experience only the record's own role nouns are read, so a bullet may still name someone else's job.
- A role phrase behind a definite determiner names one particular person's job and is left alone: "reports to the site supervisor" is not a title claim.
- Experience did not change. Every title there is the record's, on the title line and in the earlier-career line alike.

**The page**
- Skills moves to sit between the Summary and Experience. The guides put it at the end [S66, S63, S68], and **no source tests top against bottom**, so the placement is the candidate's call (SKILL.md, Rulings: Evidence first), and the owner's ruling is that a recruiter never reaches the bottom of page two. The cost is real and is written into the rule: four lines of page one at the build's default type and margins, measured on the render, where the first role used to sit. L05 does not move with it. A skill that appears only in the Skills list is still not credited, so every required tool still goes inside the bullet for the work it was used on.
- `tests/test_parse_check.py` and `tests/test_build_resume.py` built their pages by counting blocks from the top, so the move broke three tests that were not about Skills at all. They now find the section they mean by its header.

**Left alone, and why:** nothing was added to make a descriptor prove itself. The check reads a summary phrase only where a word claims a position, and a reader deciding whether "AI enablement leader" overstates a career is doing the judgment this skill leaves to the writer.

## 2.8.3 (2026-12-01)

Found in the November 30 test runs: a build named a role the writer never held. The record ran warehouse associate, then Warehouse Lead, then Shift Supervisor at one employer, and the summary called the middle role a "receiving lead", read off that role's own bullet, "led a receiving team of 12". An invented title is a factual misstatement on a document the candidate sends, and it is the one claim the record check always reaches: a background check returns the formal title from the employer's payroll [S81, S83].

The latitude sat in the summary rules, and it opened across 2.6.0 and 2.7.0. Through 2.4.4 the summary's first slot was the only place a title appeared, and it held the target's title language. 2.6.0 replaced the slots with free prose about the run of work and what the candidate has built and led. 2.7.0 added "keep one employer's points in one sentence, oldest first", which is where a promotion track gets written. Beside those sat three rules that ask for paraphrase: say it in simpler form, restate the claim shorter and at a higher level, and never copy a bullet word for word. None of them excepted a title, and the one rule that says a title is copied lived in `references/document.md` under the role layout, where it read as the title line's business.

**What changes on the page**
- New: a title is copied, never paraphrased, everywhere it reaches the page. The summary, a bullet, the headline, and the earlier-career line, not the title line alone. Never shortened, never generalized, and never read off the duties a bullet lists (`references/writing.md`, The summary; `references/document.md`, Titles).
- Changed: the three paraphrase rules now except a title. A title is the one thing never said in simpler form, and the one thing inside a sentence that is copied as it stands.
- Changed: the posting's title language opens the summary and reaches no other line. It describes the work, so it names no employer and no dates, and it never stands in for a title the candidate held.
- Changed: where one employer's sentence runs a promotion track, it names each role in the record's words.
- Changed: hard rule 1 says how a title gets invented. "Led a receiving team of 12" is not the title "receiving lead".

**Scripts**
- `draft_review.py` fails a title the candidate's roles do not hold. A role noun on its own is a description and passes ("moved up to lead", "runs a second shift"); a role noun with a word in front of it is a title, so it has to carry the record's words for one. An adjective in front of a whole title passes ("former warehouse lead"), and so does a shorter form built only from that title's own words ("shift supervisor" for "Shift Supervisor, Distribution Center"). A plural names other people, not the candidate's title, and passes. Certifications and Education are not job titles and are left alone.
- `draft_review.py --record FILE` reads the titles against the evidence they were copied from, and fails a word in a title line that appears nowhere in it. Repeat the setting for each file. Without it the check still runs, against the roles on the page, so a paraphrase in the summary fails either way.
- `tests/test_titles.py` is new: the November 30 case, with the writer's name changed, plus the lines that have to keep passing.

**Left alone, and why:** the same test run read the summary as a restatement of the bullets, since the on-time figure and the promotion track each appeared twice on one 248-word page. That repetition is the rule, not a slip. The application form has no summary field [S02], field matchers score only the skills, titles, dates, companies, and years they extract [S16], and AI graders look for the proof inside the job [S05, S31], so a claim that lives only in the summary may not count, and `draft_review.py` fails one that does. Shortening the summary to drop the repeat would reverse a rule that several sources and a live test back [L05], and it needs its own evidence: the test is the candidate's own callbacks by summary length. The run also found four of the positioning file's words to use missing from the page, though the facts behind them reached it. `positioning_check.py --resume` already reports exactly that, and the words are advisory, so the evidence still decides which line can carry one.

## 2.8.2 (2026-11-28)

Found in the 2.8.0 test runs the same day: one build put an internship from the year before the career count started into the earlier-career line, and the reader counted 17 years where the summary said 16. Work from before the count starts stays off the page or says what it was (`references/writing.md`, The summary).

## 2.8.1 (2026-11-28)

Found in the 2.8.0 test runs the same day (L08): pushed to write every claim at its largest size, two of three summaries said "halved" where the evidence held two measured runs, 40% and 50%, and a ruled form for the figure. That is a stronger word, not a larger unit.

- New: two measured results stay two ("cut the close 40% the first quarter and 50% the next," never "halved it"), and a figure the evidence or the candidate fixed in one form is said in that form (`references/writing.md`, The largest true size).
- New: `draft_review.py` flags "halved," "doubled," "tripled" and "quadrupled" for a check against the figures. A review flag, never a fail: the word is right when the evidence measured exactly that.

## 2.8.0 (2026-11-28)

The size rule pushes now, not only flags. In the 2.7.0 test the same day (L08), every build kept "10 people" beside firm-wide claims, though the evidence named the team the work served: the rule said "raise it when the evidence states the larger unit," and the builders read that as permission, not a duty. Two scripts also misread real postings.

**What changes on the page**
- New: a count of people beside the group they were is the smaller claim. When the evidence says who the people were or who the work served, the line names the group, and a number stays only where it makes the claim bigger. Where the evidence names the group but not whether the count was all of it, ask once, record the answer, and write the largest size it allows.
- New: the size pass is a step in both procedures, before the build. Every number, team, place, and result goes at the largest unit the evidence states, then the two checks. A claim left smaller than its evidence is as much a miss as one written past it.
- New: the brief's SIZE line names each claim raised and each one held back, with what the evidence lacks.
- New: the career years in the summary have to add up from the page. The first role in the count shows as a full role or in the earlier-career line. Two readers counted from the page's first date and read a true count as a stretch.
- Changed: `draft_review.py`'s head-count flag says to write the group when the evidence names it. It still never fails a line and never changes a number.

**Scripts**
- `term_coverage.py` keeps two-letter terms the posting writes in capitals (AI, ML, UX, IT, HR and others). Every word under three letters used to drop, so "AI" never counted in an AI posting. On the resume the term counts only in capitals, so the pronoun "it" never counts as IT.
- `requirement_check.py` reads "What will you need to be successful?", "Qualifications You Must Have", "Qualification We Prefer" and "Helpful experience" as the requirement headings they are. An assessment step, a link, travel, work authorization, citizenship and clearance go to their own list, "Asked on the application, not proven on the resume." Pay text, recruiting notes and copy about the job no longer count as qualifications. A "Who you are" profile reads as preferred when the posting also has a hard requirements list. On 12 live AI postings, 5 were misread before this; none are now.

**Sources**
- Added L08, the 2.7.0 against 2.6.0 test: three live postings, one candidate, six blind reads.

## 2.7.1 (2026-11-28)

Found in the 2.7.0 test runs the same day: the head-count flag fired on "the whole firm, 130 employees in 12 offices," a line that already names the whole group. It now passes a count that follows "the whole" or "the entire" and the group's name, the same way it passes "all 130 employees." Nothing else changes.

## 2.7.0 (2026-11-28)

The skill argues the case now, not only defends it. Through 2.6.0 every rule could only take away: the hard rules stopped invented facts, and the checks caught writing and parsing faults. Nothing pushed a true claim to its full size, so a session could follow every rule and hand back a resume that was accurate and small. The owner's red team of November 28, 2026 tested a method that pushes, kept what the evidence backs, and wrote the guard in beside it. The hard rules don't change.

**What changes on the page**
- New: write each claim at its largest true size: who the work served, how far it reached, and what changed, in the unit that shows it (`references/writing.md`, The largest true size). Size is a bigger true unit, never a stronger word: "built" stays built, and a split in the evidence (27 trained, the rest onboarded) stays split.
- New: two checks beside it, for every claim at size. The interviewer's next question has a true answer in the evidence that needs no caveat, and a former colleague would confirm the wording. Research backs both: answers no one can check run higher, and asking for detail shrinks them most [S149].
- New: make the case before any line is written, in both procedures. Rank what to prove: the posting's requirements in the order it leads with and repeats, or on a base resume the must-proves by how many postings require them. The ranking sets the summary's order and each role's first bullet, never the sentences, so two candidates reading the same postings don't hand in the same summary.
- New: search the whole career before asking or calling a gap. A gap means the career doesn't show it, not that no single line says it, and a pattern counts only with the entries behind it named.
- New: years in "X or a related field" come from the dated roles that did the work, and the brief lists them. Background checks verify titles and dates.
- New: how to use a blind review. "Claimed without proof" means write the proof on the page when the evidence holds it. One read is one sample.
- Changed: the summary has no fixed length. No study tests one, and three guides give limits in three different units (lines, words, sentences). `draft_review.py` asks for a reread outside 45 to 120 words, never a cut. Every clause answers something the posting asks or carries its proof.
- New: keep one employer's points in one sentence of the summary, oldest first (the skill's judgment).
- New: `draft_review.py` flags a head count of people ("10 people", "8 users") for a second look at its unit. It never fails one and never changes a number.

**Sources**
- Added S149 (Levashina, Morgeson and Campion 2012, 16,304 applicants), S153 (the UC Davis Career Center's resume guide, read at the source) and L07 (four blind reads of one resume with only the summary swapped).
- S62's row now says Stanford's four lines come with bullet points under them. S81 and S83 are now cited in the writing and tailoring references.

**Not added, and why:** a step that writes the ideal summary as a paragraph with blanks (it hands every user the same sentences), a check that raises numbers on its own (a check that can only push up is how overclaiming starts), and a flag on every before-and-after pair (the script can't see whether the evidence holds a share, and it would fire on good lines like "from 12 days to 5").

## 2.6.0 (2026-11-22)

Every rule shows its evidence. The owner's red team of November 22, 2026 graded each rule, ban and limit by the evidence behind it: research, the systems' own documents and tests, career-center guidance where three or more agree, surveys, or the skill's judgment. Two reviewers who hadn't seen the grades then checked the 20 rules that matter most on the page from the sources alone, and every disagreement was settled against the source. The owner ruled that evidence decides, not preference.

**What changes on the page**
- New: zero spelling errors, hard rule 10, checked by `scripts/spell_check.py`. Two errors cut interview odds by 7.3 points in a test with 445 recruiters; the test never tried a single error, so zero is the target because a fix costs nothing.
- New: present tense in the base form, as if "I" came before it: "Run", never "Runs". Active voice. No contractions on a resume. All three are career-center conventions, now with the guides that state them.
- New: numerals for 10 and up, and always for money and percentages. A number that opens a sentence is left alone: the guides split on it.
- Changed: three to five bullets for recent roles, no more than six, not three to four. Proving a required qualification wins over the count.
- Changed: the summary runs to four rendered lines, about 75 words, not 110 words or seven lines. Every source found points that short, and none points longer. Two guides aren't a convention, so the limit is the skill's judgment, and it holds for every candidate.
- Changed: Word stays the default, and a PDF goes out when the employer asks for one. "Never a PDF" overreached.
- Changed: page length is one page until the relevant work fills a second, two at most, never three. The year line is the skill's judgment; the one guide that names one says eight years.
- Changed: the first-bullet rule keeps its order and drops its reason ("the fourth may not get read"). No source shows later bullets go unread, and screeners in an eye-tracking lab read the whole page.
- Changed: a cliche the posting itself uses may appear once, in a bullet that proves it. The posting's exact words outrank a survey of disliked words.
- New: a flag for a self-rating in front of the role ("customer-obsessed strategist"), as the skill's judgment.

**The checks**
- `draft_review.py`: new fails for a third-person verb and a contraction; new second reads for passive voice, a written-out number, more than six bullets in one role, a self-rating, and "contributed to", which is no longer a fail because it's the honest verb when the part was one of several. The model marker words a study measured are split from the ones that are the skill's judgment; "tapestry" and "testament" aren't in that study. "Threes for rhythm" runs on the summary only: in bullets and the Skills line it flagged real lists. The bullet-length hint is 35 words, not 25, since two lines at the build's own layout hold about 35; the render still decides. Every finding prints the source it rests on, or "(judgment)".
- `draft_review.py` settings: `--serial-comma`, `--allow` for a term the posting uses, and `--totals` for confirmed career totals on a Word file. No setting moves a limit the evidence sets.
- `parse_check.py --repair`: writes a copy with the three parts a Google Docs export leaves out (document properties and web settings), and copies every other part byte for byte. Which part made Lever refuse a file wasn't isolated, so the repair is a cheap precaution, not a proven fix.
- `spell_check.py`, new: unknown and doubled words fail; real words often typed for others get a second read. It reads a hunspell dictionary file directly when no spelling program is installed, and says the check didn't run when it finds no dictionary at all.

**Moved**
- The serial comma is the candidate's choice, checked with `--serial-comma`. Style guides split, and no resume evidence favors either style. The skill's own prose keeps the one style it uses.

**Evidence first** (SKILL.md, Rulings)
- A build preference decides only where no evidence speaks, such as the comma style or the file name. Where any source bears on a rule, a preference can't push against it, and a ruling that conflicts with it gets a reversal note in the rulings file.

**Sources**
- 36 new rows, S112 to S148, the eye-tracking study, the spelling experiment, the studies of readers who mark down suspected AI use, and the career-center guides behind each convention. S135 is left out: it repeats Yale's guide line for line. "University guides" is now "University and government guides". S44's PDF code was re-read on November 23.

**Tests**
- 2.5.0's summary-length and serial-comma tests now test 2.6.0's rules. New tests cover each new check, the settings, `--repair`, and `spell_check.py`.

## 2.5.0 (2026-10-22)

The summary is a pitch, and lists take the serial comma. The owner's rulings of October 22.

**The summary** (`references/writing.md`, The summary)
- Why: the old formula (title and years, one result, one pattern, a belief line, 75 words at most) produced two summaries for a county innovation posting that the owner rejected as choppy and not a pitch. A summary sells who the candidate is and why they fit this employer. Results belong in the bullets.
- It covers three things, in whatever order and number of sentences the evidence and the candidate's voice call for: what the candidate does, for whom, and what comes of it; the run of work that matches this employer, by name, with the career's years and the range of fields; and what they've built and led. No fixed sentence slots, so Claude writes from the evidence instead of filling a template.
- Up to about 110 words or seven rendered lines. The page check in SKILL.md now reads seven lines, and `document.md` matches.
- Gone: the one-result rule, "no second role-level result", and the belief line, with its examples in `templates/rulings.md` and `templates/candidate-facts.md` and its exception under Never on a resume. A belief line only works next to an "I", and "I" stays banned.
- New: start from a summary that worked, one on a resume that got an interview or one the candidate wrote, as the voice model. Take its shape, never banned words or stale facts. It's on the Ask list in SKILL.md, and the rulings template's example records one.
- Kept: the posting's title language opens the summary, the years count the whole career, no "I", every name and number has a bullet behind it, confirmed career totals, and no copied bullets.
- Three new invented examples, each built differently. `tailoring.md`, `readers.md`, `intake.md`, and SKILL.md drop "first sentence" and "proof sentence".

**The serial comma** (`references/writing.md`, The serial comma)
- New rule: a list of three or more takes a comma before its last "and" or "or" ("strategists, designers, and interns").
- Every example and the skill's own wording follow it. Quotes in `sources.md` and old changelog entries stay as written.

**draft_review.py**
- Summary length is a REVIEW outside 45 to 110 words (was 45 to 75). Nothing counts how many results a summary names.
- New check, missing serial comma. A clear list without the comma fails: two or more commas before the "and", or one comma after a colon, "including", a preposition, or a verb that opens the sentence. "A, B and C" that can be two clauses ("In 2020, sales rose and costs fell") is a REVIEW. Two items, "Dayton, OH and Toledo, OH", "one or two", "both X and Y", an "and" inside one item of a longer list, and citations in brackets pass.

**Tests**
- `test_draft_review.py`: SummaryAsPitch (a 90-word pitch is clean, several results are never counted, the 110-word limit, "I" and names with no bullet still fail) and SerialComma (lists that fail, lists that pass, the two-clause REVIEW, the summary is read too). The Summary class's model summary is rewritten as a pitch.
- New `test_summary_rules.py`: the old formula stays gone, the new rules are stated, the length agrees in every file, and the skill's own lists use the serial comma.
- `fixtures/tells.json`: the clean line "three shifts, four plants, and 900 people" takes the comma.

## 2.4.4 (2026-10-08)

The shared marketplace moved to job-seeker-ops. No rule changed.

**Marketplace**
- `.claude-plugin/marketplace.json` is gone. The marketplace `roundofschatz`, with the same three tools under the same names, now lives in job-seeker-ops's repository, at the owner's call on October 8.
- Why: job-seeker-ops holds a copy of resume-ops and of plainspeak-writer, so it releases whenever either of them does. With the marketplace here, each move to a new tag was a resume-ops release, which changed the copy job-seeker-ops holds and needed another job-seeker-ops release, whose tag then had to move here again. In job-seeker-ops, the move rides in the release that brings the new copy in, and changes flow one way.
- A person who added `roundofschatz/resume-ops` as a marketplace removes it and adds `roundofschatz/job-seeker-ops`, once. Claude keeps one marketplace for each name, so the two can't sit side by side.

**README**
- Both READMEs point at `roundofschatz/job-seeker-ops`, and the top-level one says how to move.

## 2.4.3 (2026-10-08)

One marketplace for all three tools. No rule changed.

**Marketplace**
- `.claude-plugin/marketplace.json` lists plainspeak-writer and job-seeker-ops beside resume-ops, so the one marketplace, `roundofschatz`, installs any of the author's three tools. The owner asked on October 8 for the tools to work on their own and together.
- plainspeak-writer comes from its repository at tag v1.7, and job-seeker-ops from its repository at tag v0.4.3. When either tool releases, its entry here moves to the new tag.
- Both come over HTTPS, as `url` sources. With `github` sources, Claude Code 2.1.280 cloned over SSH, and the clone failed on a computer with no SSH key for GitHub.
- plainspeak-writer has no plugin manifest. Its entry states the version, and the root SKILL.md of its repository loads as the plugin's one skill.

**README**
- Both READMEs say what the marketplace lists, and that job-seeker-ops includes copies of resume-ops and plainspeak-writer, so a person installs it or the tools on their own, not both.

**Tests**
- A copy of this marketplace, pointed at the tags then current, installed all three plugins in an empty Claude Code setup: plainspeak-writer 1.7 with its one skill, resume-ops with its one, and job-seeker-ops with five skills and its reviewer.

## 2.4.2 (2026-10-08)

The owner's credit, a cleaned history and the first release tags. No rule changed.

**Credit**
- The README's Author section holds the owner's name and a LinkedIn link, without a job title or a city. On October 8 the owner asked for the same credit in plainspeak-writer, job-seeker-ops and resume-ops, and a title and a city go out of date and read like a bio.
- `.claude-plugin/plugin.json`: the author's link goes to the GitHub account, where the code lives, in place of LinkedIn. The README keeps the LinkedIn link.

**History**
- On October 8, at the owner's request, the repository's history was rewritten so that no commit holds the old made-up company name, since it belonged to a real company. 2.4.0's sample positioning file, its posting and `test_positioning.py` now use Switchgrass Freight Co. and the matching stamp hashes from the start, so the rename that 2.4.1 describes no longer shows in 2.4.1's diff. Every file in 2.4.1 is the same as before.
- 2.4.0 and 2.4.1 have new commit hashes: 2.4.0 is f51607b and 2.4.1 is 676503c. 2.1.1, 2.2.0 and 2.3.0 kept theirs. A project that pinned 2.4.0 or 2.4.1 by commit needs the new hash or a tag.
- The rewritten 2.4.0 passes its own tests, apart from the test on a real render that 2.4.1 fixed.

**Tags**
- Each release since 2.1.1 has a tag on the commit that released it, from v2.1.1 to v2.4.2, so another project can pin a version by name. job-seeker-ops pinned resume-ops by commit because there were none.

**Tests**
- The whole suite ran before and after the change (295 tests, 1 skipped), and passed both times.
- Every file this version changes passes plainspeak-writer 1.7's checker with no HARD hits.

## 2.4.1 (2026-10-08)

Two fixes. No rule changed.

**Scripts**
- `widow_check.py` asks `pdftotext` for UTF-8 (`-enc UTF-8`) and reads the output as UTF-8. On Windows, the `pdftotext` on the path can be the xpdf 4.00 build that comes with Git for Windows, and it writes Latin-1 unless told otherwise. It wrote the en dash in each role's dates as a soft hyphen, which the matcher drops, so every title and dates line came back COULD NOT MATCH and went unchecked. Poppler and xpdf both take the flag.
- `requirement_check.py` asks for UTF-8 the same way when it reads a PDF as evidence. It already read the output as UTF-8 and skipped any byte it couldn't read, so with xpdf, dashes and accented letters dropped out of the passages it quoted, with no warning.

**Tests**
- The made-up freight company in `tests/fixtures/positioning/` is now Switchgrass Freight Co., in the positioning file's name and text, the posting and `test_positioning.py`. The old made-up name turned out to belong to a real company. job-seeker-ops, where the sample comes from, made the same change in its 0.3.1. The stamp hashes for the posting and the notes file were worked out again (posting.md 5bc4bf94f8b5, positioning-notes.md 7a4cbb96790b), and they match job-seeker-ops's copies of both files. The resume's hash didn't change.
- Four new tests, each failing on 2.4.0. Two use a stand-in that answers the way xpdf does, so they fail before the fix on any machine. Two run the real `pdftotext` on a small PDF written by hand, so they need no LibreOffice. They fail on 2.4.0 where `pdftotext` is xpdf. The hand-written PDF helper moved to `tests/fixtures.py`, and its font now uses WinAnsiEncoding, so a line can hold an en dash or an accented letter.
- The whole suite ran before the change (291 tests, 1 skipped, 1 failure: `test_widow_check_on_a_real_render`, on Windows with xpdf's `pdftotext`) and after it (295 tests, 1 skipped, no failures).
- Every file this version changes passes plainspeak-writer 1.7's checker with no HARD hits, apart from code in the Python files: minus signs, command-line flags and the en dash in a test resume's dates. 2.4.0 had each of those hits, and none sits on a line this version changed.

## 2.4.0 (2026-10-05)

job-seeker-ops 0.2.0 adds candidate-positioning, which writes one positioning file per posting: the case for the candidate, a requirement map with the evidence behind each row, the proofs ranked for the posting, the words the candidate can claim, and what stays off the page. This version reads that file when it's there. Without it, nothing changes: no existing script reads the file, the Level Set stays at six lines, and the brief and the delivery are the same as in 2.3.0.

**Procedure**
- Intake looks for a positioning file for the posting beside the evidence and reads it with the new `positioning_check.py`. A file that isn't confirmed, or that was built from another copy of the posting, isn't used, and the brief says why.
- The file sets direction and order, and it isn't evidence. Its proof bank and requirement map show which evidence leads, its case lines set the summary's direction, and its words to use feed the term check. Every fact still comes from the evidence and the rulings file, and a ruling beats the file. The rules sit in `tailoring.md`, A positioning file, with a pointer from `intake.md`.
- With a file in use, the Level Set gets a seventh line and the brief gets a POSITIONING line. When job-seeker-ops's submission-review skill is also available, the delivery ends with one line offering a submission review.

**Scripts**
- New `positioning_check.py`. At intake it says whether the file can be used, checks that the posting is the copy the file was built from, and prints the case lines, the proofs marked for the resume, the requirement map, the words to use and the keep-off list. With `--resume`, it fails when a phrase from the keep-off list is on the built resume, and lists which words to use the page holds, matched with `term_coverage.py`'s own matcher. No existing script changed.

**Tests**
- New `tests/test_positioning.py`, with a sample positioning file and its posting and resume in `tests/fixtures/positioning/`, saved as Markdown since the repository ignores .txt files. Each test of the new behavior fails on 2.3.0. Two more guard the rest: the Level Set block stays at six lines, and no other script reads a positioning file.
- The whole suite ran before the change (279 tests, 3 skipped) and after it (291 tests, 3 skipped), and every test passed both times.
- Every file this version adds or changes passes plainspeak-writer 1.4.1's checker, and the 1.5 build's, with no HARD hits, apart from two date ranges in the sample resume, such as "Aug 2021 - Present". The sample is test writer B's resume from job-seeker-ops, kept byte for byte. The owner ruled on October 5 that a range outside prose may keep its dash, and the checker doesn't follow that ruling yet.

**Left for later**
- A check that one bullet doesn't repeat another word for word. On October 5 the owner ruled that no sentence repeats word for word within one piece, and `draft_review.py` only asks for a second look when the summary copies a bullet. Adding the check now would change a build that has no positioning file, so it waits for the next version.
- Whether resume-ops runs plainspeak-writer's checker in place of its own voice checks. Its own checks stay as they are for now.

## 2.3.0 (2026-09-30)

A live build on September 30 showed three faults. `detect_ats.py` couldn't name the system behind a job link on rippling-ats.com, and its note said nothing in the link named a system, though the host said "rippling". A bullet counted seven decisions and never said what they were about. Another said "own" where the sentence meant the same thing without it.

**Hosts**
- rippling-ats.com runs on HiringThing, which sells its system under partners' names; its partners sell this one as Rippling ATS. All six boards checked there say "Powered by HiringThing" (L06). `detect_ats.py` now names HiringThing, with HiringThing's own form and AI facts, on rippling-ats.com, hiringthing.com, applicant-tracking.com and prismhr-hire.com. Rippling's facts stay with Rippling Recruiting on ats.rippling.com. Had rippling-ats.com been added as Rippling, the check would have printed facts for the wrong product.
- A check of all 26 host rules against the links each vendor uses today found more: Eightfold's EU and government domains, NEOGOV's SchoolJobs site, and SAP's own job site, which now sends applicants to SmartRecruiters in place of SuccessFactors.
- A host that holds a vendor's name but matches no rule now says so and points to the page footer. It no longer says nothing in the link names the system, and it doesn't print that vendor's facts: this case shows the name can belong to someone else's product.
- `term_coverage.py` reads vendor names from the same list, as whole words inside a host word. It now finds the employer's name on links to ats.rippling.com, jobs.eu.lever.co and careers-<company>.icims.com. Before, it could list the employer's own name as a missing term.
- `readers.md` adds Rippling Recruiting and HiringThing: what each form fills from a resume, as far as the vendors say, and a row for each among the AI graders.

**Writing rules**
- Name what you count, rewritten. A count of abstract things (decisions, directives, priorities, themes and the like) names its set: what it was about or for. It doesn't need every item. "Key" and "strategic" name nothing. If the evidence can't name the set, the count comes off. A count of concrete things (stores, interviews, employees) is scope. The same rule covers a label like "key insights".
- The builder takes the name from the evidence while settling each claim (SKILL.md, step 4).
- `draft_review.py` fails a count that names nothing and a label built on a generic word, and flags a count for review when the words after it may only say whose set it was. Across 213 bullets from one candidate's past resumes and the 74 clean test sentences, it flagged no line wrongly.
- Words the sentence already means: a new section in `writing.md`. "Each and every", "was able to", "end result" and six more fail. "Own" after a possessive, "personally", "successfully", "actual" and "new" after a build verb are flagged for review, because each one sometimes changes the meaning ("its own P&L").

**Sources**
- New rows S102 to S111: HiringThing's white-label, partner, parsing and AI pages, Rippling's resume, screening and AI settings pages, and NEOGOV's SchoolJobs launch. L06 records the live host check. S37 now also backs Rippling's row among the AI graders.

**Tests**
- 19 new tests, each failing on 2.2.0: the new hosts, the note for an unmatched host that holds a vendor's name, the employer name on the three link shapes, counts and labels that name nothing, and redundant words.

## 2.2.0 (2026-09-28)

The procedure now matches what the skill is for: evidence in, a resume for one posting out. From the first package on September 11 through 2.1.1, SKILL.md made a base resume a prerequisite ("If the candidate has no base resume, build it first") and built every tailored resume from it. The red teams checked whether the rules were true. None checked the procedure against the intent.

**Procedure**
- The tailored resume is the main procedure, built from evidence: Level Set; intake (the contact block, then whatever the candidate gives, one file or many, in any format); read the posting; map the evidence to it; write, build, check and deliver.
- The base resume is an optional mode for job boards and referrals when there's no posting. Its 8-to-12-postings method stays. It's never a prerequisite.
- Every next posting starts from the evidence. A resume built earlier can be one more input, never the starting point.
- The facts file is optional, offered after the first build. When the evidence is already a career record the candidate keeps, no second copy is made.
- One record, every resume: titles, companies, cities and dates come from the evidence and read the same on every resume built from it. `profile_check.py` stays as the check.
- Level Set: Mode reads Tailored resume, Base resume or Review only, and an Evidence line names each file loaded in place of the facts-file line.
- Hard rule 7: a file under the read-whole line (about 2,000 lines or 150 KB) is read start to end; a file over it is searched. No qualification is dropped because a file was too big to read.

**Scripts**
- `requirement_check.py --evidence` reads evidence as well as a resume: Markdown, text, DOCX, and PDF through `pdftotext`. It splits each file on its headings, prints a map of them, and returns the best passages for each qualification with the file, heading and line. For a list qualification it looks for passages that cover different parts of the list.
- `build_resume.py` no longer writes an Application element in `docProps/app.xml`. It named the tool, and anyone who opened File, Properties in Word could see it. Every part the file had stays, and no part names the tool.

**Docs**
- The SKILL.md description, the Level Set, both procedures, `intake.md` (evidence in any format; small and large evidence), `tailoring.md` (what changes from one posting to the next, rewritten around evidence), the facts template and both READMEs.

**Tests**
- New: evidence search on Markdown, text, DOCX and PDF; no trace of the tool in any part of a built DOCX; SKILL.md makes nothing a prerequisite for a tailored resume.

## 2.1.1 (2026-09-28)

Published on GitHub as a Claude plugin. No rule changed.

- Packaged as a plugin with a marketplace file, so Claude can install it from the GitHub repo and pick up each new version without a manual upload. `.claude-plugin/plugin.json` holds the version, and the new `tests/test_version.py` fails when it, SKILL.md and this file disagree.
- The live-test rows name the form system, not the employer.
- Install steps match Claude's current menus (Customize, Skills and Customize, Plugins).

## 2.1.0 (2026-09-28)

After a second red team: three research passes on first-hand sources, a check of every cited source, and live tests on Greenhouse and Lever with a made-up resume.

**Sources**
- New `references/sources.md`: every source the skill cites, by ID, with its date, grade, URL, what it supports, a quote, and where it is used (101 outside sources, 5 live tests). Every outside fact in SKILL.md, the references and `detect_ats.py` cites an ID. New `tests/test_sources.py` fails on a missing, unused or mislisted ID.
- Corrected against the sources: the Princeton grader figures (98 to 99% with three differing qualifications, 82 to 93% with one); Greenhouse Talent Matching (Real Talent add-on, "Needs manual review" on opt-out, skills taken from anywhere in the resume); HiredScore sold as its own product; ADP's 2026 FAQ; LinkedIn Hiring Assistant grading employer-system applicants; SmartRecruiters and Paradox added; the hidden-text study measures prevalence, not detection; the California, Colorado and Illinois rules in full, plus California's FEHA rules; Workday's field list cited to the 2026 manual; Yale, Kellogg and Insight Global citations that didn't hold, dropped or narrowed; the ResumeGo gap test stated as run.

**File**
- `build_resume.py` writes every part Word writes (document properties, settings, web settings, font table, theme) and Word's standard styles. Lever's parser (Textkernel) refused the six-part file 2.0.1 wrote and parsed the same text saved as a complete Word file.
- `parse_check.py` warns when a DOCX lacks those parts.

**Layout and outline**
- The job title is bold as well as the company line (Ladders 2018 eye-tracking). `--plain-title` keeps the look the Workday tests used.
- The section outline is confirmed on the evidence and stated with it: Summary, Experience, Education, Certifications, Skills. Skills goes from optional to included whenever there is something concrete, one line at the end; the proof stays in the bullets. No Accomplishments or Highlights section.
- Company names keep a legal suffix without a comma ("Acme Inc."), which Greenhouse and RChilli say helps recognition.

**Titles and the record**
- New section in `readers.md`, The record check: background checks verify titles and dates against the employer's record; Lever flags work-history consistency; LinkedIn lets colleagues vouch for work history. A reorder of the formal title's own words is low risk; an added word is medium risk unless the formal title goes into the forms. The post-upload review and the brief now show the formal title.
- New `profile_check.py`: compares the resume's titles, companies and dates with the candidate's LinkedIn jobs file (Positions.csv from LinkedIn's data download). No browser needed.

**Diagnosis**
- "No replies after twenty sends" becomes about fifty tailored sends: at recorded interview rates of 3 to 6%, zero in twenty happens by chance a third to half the time.

## 2.0.1 (2026-09-28)

Five edits after the v2.0 after test and the candidate's review.

- Summary: the one-repeat cap is retired. The summary says in simpler form what the bullets below prove, every claim has a job behind it, and nothing is copied from a bullet word for word (`writing.md`). `draft_review.py` no longer fails repeats; it flags a word-for-word copy for a second look (REVIEW).
- Years: the summary's years count the whole career, this year minus the year the career started; a posting's "N years in X" still counts only the jobs that did X (`writing.md`, `tailoring.md`).
- Career totals: a total the candidate confirmed that spans several jobs may stay in the summary with no single job behind it. Listed under `career_totals` in the JSON source, which `draft_review.py` reads (`writing.md`, `document.md`, `readers.md`, facts template).
- Skills: "Workday never fills skills" is gone. Each Workday site handles Skills its own way (none filled, suggested from the file, type-and-pick); check the Skills box every time and remove anything wrong (SKILL.md, `readers.md`, `document.md`, `detect_ats.py`).
- Blank company tip in the post-upload review: if a company comes back blank, look at the last bullet of the job above it and move it up or reword its end. A tip from one case, not a rule (`readers.md`).

## 2.0 (2026-09-28)

Rebuilt after a red-team review of 1.6: a before run on eight live postings, four research passes on 2025 to 2026 sources, and a live Workday upload test.

**Readers**
- Four readers instead of three: the application form, the AI grader, the recruiter, the hiring manager.
- Retired the claim that there is usually no machine score. Most major systems now sell AI grading; Workday HiredScore's A to D rule needs every required qualification met for an A or B.
- Removed the unsourced claim about what a resume's Skills header does in Workday, and every rule that rested on it (skills-cluster labels and delimiters, the five-header rationale).
- Removed other claims no primary source supports: a second, longer file for Workday; a Workday skills count; the upload filling the Skills box; parser accuracy figures; knockout questions always running first; a federal grade rule; one employer's upload-page instruction stated as Workday's own.

**Tailoring**
- The work order is a requirement check (new `requirement_check.py`): every required qualification is proven in a role line, written into the role where the work happened, or named as a gap. Replaces "the missing Tier 1 terms are the work order".

**Summary**
- Prose only, three to four lines, about 50 to 70 words. No career-level bullets, no keyword strip, implied first person, counts name what they count.
- Uses the posting's title language and one proof that answers the posting's top requirement; at most one claim repeats a role bullet.
- One belief sentence in the candidate's own words, without "I".

**Skills**
- Required tools go inside the bullet where they were used. The Skills section is optional and one line. Per-role "Skills:" lines are not used.

**Roles and layout**
- Company-first role layout, set by a live Workday test on 2026-09-28: 8 of 8 titles, companies, cities and dates right, against 2 of 8 fully right for the 1.6 layout.
- Titles have no comma or parenthesis: Workday keeps only the text before either. A title with a qualifier is written descriptor first ("Supply Chain Senior Analyst").
- Every role gets a city and state. Every role in the last 15 years gets at least one bullet. Older roles go in one earlier-career line.
- Never three pages for a US private-sector resume.

**Process**
- The contact block is the first intake question.
- The post-upload form review is a required step, with one checklist for form-filling systems and a note for systems with no form.
- Rulings land the same day: general rules in the skill with a version bump, candidate rulings in the candidate's rulings file. The rulings template now holds build preferences as well as facts.

**References**
- Nine reference files cut to five, one rule in one place: `readers.md`, `document.md`, `writing.md`, `tailoring.md`, `intake.md`. Every source dated at the point of use. All examples are neutral and from mixed fields.

**Scripts**
- `detect_ats.py`: host, path and query-parameter patterns (gh_jid, ashby_jid, iis, Jibe, Eightfold, Rippling, Paycom, BrassRing, NEOGOV and more); names 30 of the 39 test links; reports form behavior and AI grading with doc dates; stale Workday note removed.
- `term_coverage.py`: finds "What you bring", "Qualifications" and other headings; job title forced into Tier 1; stable term list between runs; no tier dropped by the top-N cut; fixed false matches ("master" in "Master Plan", "10+", the employer's name); `--composite` for base resumes.
- `draft_review.py`: all 24 general AI-writing tell classes; exact industry terms pass ("utilization", "statistically significant", "substantial completion"); summary rules; first-person check; skills evidence from role bullets only, whole-word matching; tell fixture in `tests/fixtures/tells.json`.
- `build_resume.py`: v2 source format with structured `role` blocks; company-first layout; refuses comma titles, missing cities, empty recent roles, summary bullets, a second Skills line; tighter default spacing that holds two pages.
- `parse_check.py`: reports a structure check, not a Workday prediction; counts date formats only on date ranges; images fail.
- `widow_check.py`: matches lines that break at a hyphen or minus sign.
- `render_pdf.py`: writes the check PDF to a temp folder; no hard-coded container path.
- `corpus_triage.py`: finds roles and employers in two-line, one-line and heading formats; no more "one employer only" on every target; no invented bullet-count figure.
- Tests split per script; `python tests/run_tests.py` runs them all.

## 1.6 and earlier

No changelog was kept. The label 1.6 covered two opposite positions on the skills budget, and 1.5 covered two on the separate Workday file. That's why this file exists.
