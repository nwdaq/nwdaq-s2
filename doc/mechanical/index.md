# Mechanical design

The nwDAQ-S2 platform is built from modules stacked on top of each other. Each module is a milled frame with a common
outline, holding its own electronics in an inner compartment. Stacked modules form a single sealed enclosure, held
together by screws passing through all of them.

The following sections specify the module types, the module outline, its cross section and the available module heights, the sealing
of the joints between stacked modules, the mounting holes and the stack assembly, the stacking connector, and the freedom left to the implementer in the module
internals and in the openings in the module walls, the side features, the pressure equalization and the mounting of the stack.


## Module sides

The sides of a module are named after the cardinal directions, as seen in the top view of the module (see the
[module outline](module-outline.md)):

- **north** (``N``), the top side of the top view,
- **south** (``S``), the bottom side of the top view,
- **east** (``E``), the right side of the top view,
- **west** (``W``), the left side of the top view.

The corners are named accordingly (``NE``, ``NW``, ``SE`` and ``SW``). Each side has its own purpose, see the
[module openings](module-openings.md).
