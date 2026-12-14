# Responsibility-driven design vocabulary

Paraphrased from Wirfs-Brock and McKean, *Object Design* (2003). Use these terms with these
meanings.

## Core terms

| Term | Meaning |
| --- | --- |
| Candidate | A proposed object, not yet committed to. Most candidates become classes; some are renamed, merged, split or dropped. |
| Role | A set of related responsibilities. When only one kind of object ever plays it, role and object are the same; when several could, the role is a slot any of them can fill. |
| Responsibility | An obligation to know something, do something or decide something. Larger than a single method or attribute. |
| Collaborator | An object or role that another calls on to fulfil a responsibility. |
| Collaboration | An interaction between objects or roles. |
| Contract | The terms of a collaboration: what a client may ask, its conditions of use, and its aftereffect guarantees. |
| Conditions of use | What must be true for a request to be valid. |
| Aftereffect guarantees | What the object promises is true once it has done its work. |
| Neighbourhood | A group of objects that work together on a larger responsibility and collaborate freely with each other. |
| Control centre | The place in a design where objects that control and coordinate a task live. |
| Trust region | A part of the system whose objects trust each other's requests. Objects at its edges check incoming requests and protect against failures outside it; objects inside don't. |
| Hot spot | A place where the software must support variations. Recorded on a hot spot card: its name, a general description, and examples of the variations. |

## Role stereotypes

An object may blend stereotypes. Blending often makes an object smarter, such as an
information holder that also computes with its information.

| Stereotype | What it does | Usual place in a hexagonal design |
| --- | --- | --- |
| Information holder | Knows and provides information | Domain entities and value objects |
| Structurer | Maintains relationships between objects, and information about those relationships | Domain aggregates and collections; repository roles |
| Service provider | Performs work and offers computing services | Domain services and policies |
| Coordinator | Reacts to events by delegating tasks to others | Application service |
| Controller | Makes decisions and closely directs others' actions | Application service; use sparingly |
| Interfacer | Transforms information and requests between distinct parts of a system | Driving and driven adapters |

## Control styles

The styles lie on a continuum. Most good designs fall between centralised (but not overly
so) and delegated (but not dispersed).

| Style | Where decisions are made | Watch for |
| --- | --- | --- |
| Centralised | In one controller; the objects it uses mostly do as they're told | Complex branching in the controller; the controller depending on information holders' contents; objects coupled through the controller; all the interesting work in one place |
| Clustered | A variant of centralised: several controllers, each owning a part of the decisions | The same, spread over a few objects |
| Delegated | A coordinator decides what should happen; the objects around it decide how, and both know and do things | Delegation carried too far: single-client helpers, requests without enough context, many collaborations and little work |
| Dispersed | Spread across many objects that each do little; no control centre can be found | Long chains to dig out information; little value added by each object |

Wirfs-Brock and McKean prefer delegated control when it suits the problem. When a framework
already dictates a control style, go with it.

## Three ways to fulfil a responsibility

An object can do all the work itself, ask others to help with parts of the work, or
delegate the whole request to a helper.
