# Glossary: <project>

The language of the business domain, agreed between the developer and Claude. Use these
terms, spelled this way, in the plan, the cards, and the names of classes, methods and
tests.

- Business terms only. Design terms (port, adapter, coordinator) are defined elsewhere.
- State the preferred term positively: "Always use *Booking* instead of *Reservation*."
- Link each term used in another definition to its own entry.
- When a word means different things in different parts of the business, give each part
  (bounded context) its own section.
- Keep it short enough to read whole.

## Contents

- [Booking](#booking)
- [Guest](#guest)

## Booking

A [Guest](#guest)'s agreed stay in one room, from an arrival date to a departure date.
Always use *Booking* instead of *Reservation*, *Order* or *Slot*.

Verbs: a Guest *makes*, *amends* or *cancels* a Booking.

## Guest

A person who stays in a room. Always use *Guest* instead of *Customer*, *Client* or
*User*.
