# Part cross reference

This section aims to provide part numbers, links to manufacturers and distributors and (when applicable)
to relevant norms and standards of all components required and/or usable for the platform.

The listed parts are recommendations only. Implementers are free to use alternative parts if their specifications
match the specifications of the listed parts.

## O-ring

The O-ring sealing the joint between stacked modules, see [stacking and sealing](mechanical/stacking-and-sealing.md).

|Material             |Size (ID × CS)   |Description |
|---------------------|-----------------|------------|
|Silicone, 50 Shore A |76 mm × 2 mm     |Module joint O-ring, one per module |

/// table-caption
Module joint O-ring
///

## Stacking connector

The board-to-board stacking connector, see [stacking connector](mechanical/stacking-connector.md). The Harting,
ERNI and ept series below are intermateable and share the footprint, so a connector of one manufacturer mates with a
connector of the opposite gender from any other.

|Connector          |Harting *har-flex*  |ERNI SMC |ept One27     |KLS                      |
|-------------------|--------------------|---------|--------------|-------------------------|
|Male 1.75 mm       |15 11 012 2601 000  |244836   |403-52012-51  |KLS1-B0112-675M-12-T3-R  |
|Male 3.25 mm       |15 12 012 2601 000  |244854   |403-53012-51  |KLS1-B0112-825M-12-T3-R  |
|Male 4.85 mm       |15 13 012 2601 000  |234206   |403-54012-51  |KLS1-B0112-985M-12-T3-R  |
|Female 6.25 mm     |15 21 012 2601 000  |154805   |404-52012-51  |KLS1-B0112-625F-12-T3-R  |
|Female 9.05 mm     |15 22 012 2601 000  |154717   |404-53012-51  |KLS1-B0112-905F-12-T3-R  |
|Female 13.65 mm    |15 23 012 2601 000  |234198   |404-54012-51  |KLS1-B0112-136F-12-T3-R  |

/// table-caption
Straight stacking connectors, 12 positions
///

|Connector  |Harting *har-flex*  |ERNI SMC |ept One27     |KLS                      |
|-----------|--------------------|---------|--------------|-------------------------|
|Male       |15 15 012 2601 000  |154763   |403-51012-51  |KLS1-B0112-420M-12-T3-R  |
|Female     |15 25 012 2601 000  |154740   |404-51012-51  |KLS1-B0112-385F-12-T3-R  |

/// table-caption
Right angle stacking connectors, 12 positions
///

> [!note]
> The right angle connectors are WIP, see [stacking connector](mechanical/stacking-connector.md).

ERNI is part of TE Connectivity since 2017 and the SMC series is sold under the TE brand. ept also offers the low-
and mid-profile One27 connectors under ``413-``/``414-`` part numbers.

KLS (Ningbo KLS Electronic, China) designates the straight male connectors by their overall height, which is the
stacking height plus ``5 mm``. The KLS connectors share the footprint and stacking heights, but KLS does not state
intermateability with the other series and rates the contacts for ``0.5 A`` only. They have not been tested with the
platform yet.
