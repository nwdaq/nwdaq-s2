# Stacking connector

Stacked modules are interconnected with board-to-board connectors on their PCBs. The stacking connector is a straight
SMT board-to-board connector with ``12`` positions in two rows of ``6``, ``1.27 mm`` pitch, mechanically and
electrically compatible and intermateable with the Harting *har-flex* series. Connectors of other series with the same
mating face, footprint, locating pegs and stacking heights (such as ERNI SMC or ept One27) MAY be used. The male and
the female connector are each used in three stacking heights. The stacking height is the distance from the PCB
surface to the seating plane, where the mated male and female connectors meet:

|Connector  |Stacking height |PCB side |
|-----------|----------------|---------|
|Male       |``1.75 mm``     |Bottom   |
|Male       |``3.25 mm``     |Bottom   |
|Male       |``4.85 mm``     |Bottom   |
|Female     |``6.25 mm``     |Top      |
|Female     |``9.05 mm``     |Top      |
|Female     |``13.65 mm``    |Top      |

/// table-caption
Stacking connectors
///

Part numbers of compatible connectors from several manufacturers are listed in the
[parts cross reference](../parts.md#stacking-connector).

The female connector is placed on the top side of the module PCB and the male connector on the bottom side, both at
the same position. The male connector of a module mates with the female connector of the module below it. The base
module only has the female connector and the cover module only has the male connector.

![Stacking connector position, top view](../assets/figures/connector-position.svg)

The connector position is given in the top view of the module, from the module centre:

- The connector centre is ``25 mm`` to the ``W`` and ``15 mm`` to the ``N`` of the module centre.
- The rows of the connector run in the ``N``-``S`` direction, the ``a`` row ``6 mm`` to the ``W`` of the ``b`` row.
- Pins ``a1`` and ``b1`` are at the ``N`` end of the rows, pins ``a6`` and ``b6`` at the ``S`` end.
- The locating pegs are on the connector centre line, ``10.77 mm`` apart.

The pin positions are the same for the female and the male connector in the top view, so each pin connects to the
pin with the same name in the modules above and below.

## Stacking height

The seating planes of the connectors lie on the module faces: the seating plane of the female connector MUST lie in
the plane of the module top face and the seating plane of the male connector in the plane of the module bottom face.
The male seating plane MAY lie up to ``0.5 mm`` above the module bottom face; the mated connectors are then not fully
inserted, which is taken up by their ``1.5 mm`` wiping length.

With a horizontal PCB, the module height is the sum of the male stacking height, the PCB thickness and the female
stacking height, plus the gap between the male seating plane and the module bottom face. The practical combinations
are:

|Module height |Male         |Female       |PCB thickness |Gap        |
|--------------|-------------|-------------|--------------|-----------|
|``10 mm``     |``1.75 mm``  |``6.25 mm``  |``2.0 mm``    |``0 mm``   |
|``10 mm``     |``1.75 mm``  |``6.25 mm``  |``1.6 mm``    |``0.4 mm`` |
|``15 mm``     |``4.85 mm``  |``9.05 mm``  |``1.0 mm``    |``0.1 mm`` |
|``15 mm``     |``4.85 mm``  |``9.05 mm``  |``0.8 mm``    |``0.3 mm`` |
|``15 mm``     |``3.25 mm``  |``9.05 mm``  |``2.4 mm``    |``0.3 mm`` |
|``20 mm``     |``4.85 mm``  |``13.65 mm`` |``1.2 mm``    |``0.3 mm`` |
|``20 mm``     |``4.85 mm``  |``13.65 mm`` |``1.0 mm``    |``0.5 mm`` |

/// table-caption
Connector and PCB combinations for a horizontal PCB
///

No combination reaches a module height of ``25 mm`` or more with a horizontal PCB. Higher modules use a vertical PCB
with right angle connectors, or several PCBs. The base module only carries the female connector and the cover module
only the male connector, so their height is not limited by the connector combinations.

The cross sections below show the connectors in a ``10 mm`` high module with a horizontal ``1.6 mm`` PCB (from the
manufacturer 3D models, sectioned through the contacts) and in a ``30 mm`` high module with a small vertical PCB carrying
right angle connectors. The vertical PCB is placed on the ``W`` side of the connectors, in the ``1.3 mm`` space left
between the connector bodies and the compartment wall. A ``1.2 mm`` thick PCB glued to the wall is RECOMMENDED. The
connectors of the modules above and below are dashed.

![Stacking connector in a 10 mm module with a horizontal PCB, C-C section](../assets/figures/connector-section.svg)

![Stacking connector in a 30 mm module with a vertical PCB and right angle connectors, C-C section (connector bodies simplified)](../assets/figures/connector-section-vertical.svg)

> [!note]
> The right angle connectors and their stacking heights are WIP.
