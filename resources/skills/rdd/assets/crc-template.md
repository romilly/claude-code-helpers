# <Use case or neighbourhood name>

## Design story

<One or two paragraphs: what this does, what is similar, what success looks like, what is
hardest.>

Themes: <theme>; <theme>; <theme>

## Control centres

| Event | Received by | Control style | Rationale |
| --- | --- | --- | --- |
| <event> | <Candidate> | delegated | <one sentence> |

## Candidate: <Name>

- Kind: object                <!-- object | role | module -->
- Stereotypes: <coordinator>
- Purpose: A <Name> is a <stereotype> that <knows or does ...>.
- Layer: application          <!-- domain | application | adapter -->
- Code: <package.module.ClassName, once it exists>
- Trust: <border: checks incoming requests | inside: trusts collaborators>

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| <Strong verb + object> | doing | [<RoleName>](#candidate-<rolename>) |
| <...> | deciding | [<RoleName>](#candidate-<rolename>), [<Other>](#candidate-<other>) |
| <...> | knowing | — |

Contract:
- Conditions of use: <what a client must ensure>
- Aftereffect guarantees: <what holds afterwards>

## Candidate: <RoleName>

- Kind: role
- Stereotypes: interfacer
- Purpose: A <RoleName> is <the system's view of ...>; it <transforms ...>.
- Port: <package.ports.RoleName>
- Players: <FakeRoleName> (tests), <RealRoleName> (adapter), linked to their cards if they have one
- Trust: border

| Responsibility | Kind | Collaborators |
| --- | --- | --- |
| <...> | doing | — |

## Hot spots and open questions

- <variation or question>
