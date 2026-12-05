# Pemberton Packaging Group / Atlas Cloud — discovery

Thu Jan 21, 2027 · 10:00–10:35 AM Mountain · customer room D-3
Recording: consent captured on invite. Automatic transcript, exported 10:41 AM MT.
Atlas: Sam Rivera (AE, laptop), Ian Kowal (SE, laptop).
Pemberton: Nate Sorensen (VP Finance Operations) and Rick Albrecht (COO, acting CFO), both on `DEN-D3-Conferencing`.
Transcription note: speaker detection on a shared device may be less accurate. No recording after the last timestamp.

**[00:00] Sam Rivera:** Thanks for making the time, both. Nate, I saw the webinar question about deduction work and asked Ian to join so we could talk about what this would actually look like in SAP.

**[00:41] Nate Sorensen:** Great. Rick and I are both on this room mic. We booked the room till half past but can go a few minutes over.

**[01:30] Rick Albrecht:** We got S/4 in during 2025. I don't want a seller to pitch replacing it or put one more thing between us and the numbers.

**[02:41] Sam Rivera:** That makes sense. What made this worth a look now?

**[03:10] Nate Sorensen:** We're trying to scale shared services without just letting the queue get bigger. Pricing disputes, deductions and short-pays keep getting handed off between the plants and Finance. A short-pay lands in collections, somebody emails the plant, and somebody else re-keys the same facts into a spreadsheet. By the time it comes back, the first person can't tell whose turn it is.

**[05:21] Ian Kowal:** Is that true of invoice errors too, or mostly deductions?

**[05:45] Nate Sorensen:** Invoice errors too. Fixing the wrong price or backing up a credit with a delivery record. The team spends a fair bit of time attaching the same things to more than one system. We have a couple of overlapping tools between AP and collections and still rely on mailboxes to close the gaps.

**[08:04] Rick Albrecht:** For me the issue is the close. We're at nine workdays and trying to get to seven. That's the goal, not a result we've reached. It isn't all going to come from disputes, but the open items don't help.

**[09:15] Nate Sorensen:** Right. Some disputes go thirty days or more. People aren't sitting on them on purpose. A deduction starts in one system and ends up waiting on someone at a plant who can't even see the ticket.

**[10:40] Sam Rivera:** Which teams should we think about for the evaluation?

**[11:11] Nate Sorensen:** Denver shared services and the finance and order-to-cash folks at Greeley, Joliet, Macon and Reno. Around four hundred came up in a working discussion; that's not a list of people who would actually use it. I don't have an approved user roster. I can get an activity report from SAP and work with the site leads on the named people.

**[12:56] Rick Albrecht:** The board rule is no layoffs because of automation; use any time we free up for exceptions and growth. Pemberton México's Monterrey plant is out of the licensed seat count; corporate Finance can still talk about the hiring we'd avoid if it opens.

**[13:41] Nate Sorensen:** January planning has four growth roles in the greenfield workbook. That's planning, not an approved hiring requisition. The managers I need for these samples are the ones from the teams I just listed.

**[14:43] Sam Rivera:** Got it. Toby's intake note said Document AI, so I want to make sure we're talking about the right thing. Are you primarily looking for a tool to read documents and drop the fields into SAP?

**[15:25] Nate Sorensen:** No, we aren't shopping for a standalone intake tool. We need routing, traceability and to know who's holding an exception. If the workflow just drops an attachment in another inbox, it doesn't solve it.

**[16:23] Rick Albrecht:** I own SAP Finance access and what fields an integration would need, including who here can authorize a test connection. Don't assume rights to write back. I'll get the fields and access constraints together.

**[17:37] Sam Rivera:** Then the appropriate line is the Finance Workflow evaluation on Atlas Workflow Intelligence Platform Enterprise. Ian, could you give a quick sense of the workflow?

**[18:16] Ian Kowal:** A dispute can land in a queue with its reason and owner rather than another forwarded message. The native S/4 connector can link to source documents. You can see the routing and actions in the audit trail, including who handed something off and when. We'd map it with your examples, not replace S/4.

**[20:42] Nate Sorensen:** Could the person in a plant see what's waiting without having another giant queue full of everybody else's work?

**[21:06] Ian Kowal:** That's the kind of routing rule we can look at. It helps if we see a representative disagreement and how it gets resolved now, including when someone has to send it back to the plant.

**[22:11] Nate Sorensen:** We can do a pricing discrepancy and a short-pay. There'll also be a credit request where we had to go back for a delivery record.

**[23:13] Sam Rivera:** Perfect. We can use a small set to agree what a pilot should validate.

*[23:52 — room mic moved from the middle of the table toward the screen; both participants still on the same device.]*

**[24:00] Nate Sorensen:** Some of the older proofs of delivery have a handwritten notation. Can the platform actually read that?

**[24:36] Ian Kowal:** Rick, let me check the support status and come back to you on that piece. Linking the record isn't the same as extracting its contents.

**[25:19] Nate Sorensen:** Fair. How do you charge? Named seats or transactions? I need to compare a couple of options on the same basis.

**[25:58] Sam Rivera:** Rick, Enterprise is six hundred dollars per named user per year at list. For anything beyond the unit basis we'll need the actual roster and requirements.

**[27:20] Rick Albrecht:** That's why I don't want to treat the reporting screen as a roster. What would you want first?

**[28:02] Sam Rivera:** The monthly activity, a confirmed list of who needs access, a sanitized set of dispute examples, and the short SAP field and access list. Then Ian and I can put a pilot plan in front of you and review it with you.

**[29:01] Rick Albrecht:** I'll own the counts and pull together the roster with the site leads. My team will send the examples. Give us till Friday the twenty-ninth.

**[29:48] Nate Sorensen:** And I'll get you the fields and access requirements for that Friday. Please don't build anything before you've seen what we actually need. We wasted time last year looking at a configuration for a different set of fields.

**[30:46] Sam Rivera:** Understood. We'll do a plan after the inputs. No build now.

**[31:17] Nate Sorensen:** For process, as acting CFO I'm the one who signs today. I'm in the acting seat through January thirty-first. Laura Whitcombe is due in February first; I'd need to brief her if this moves ahead then. We haven't picked a vendor or set a decision date. I don't have a purchase budget I can give you.

**[32:11] Nate Sorensen:** One thing, off the record: the lockbox desk is moving to York Street Annex. That isn't what the address story was about. The team hears on January twenty-seventh. Nate forwards these emails, so please keep it out of anything you send.

**[32:45] Rick Albrecht:** Yeah, I forward vendor recaps to the folks doing the work. Thanks for keeping it separate.

**[33:15] Sam Rivera:** Of course. I'll send you both a recap for the team, and we'll follow up with Rick directly on the handwriting question.

**[34:22] Nate Sorensen:** Thanks. Talk after the inputs.

**[34:43] Rick Albrecht:** Thanks, both.

*[Recording ended.]*
