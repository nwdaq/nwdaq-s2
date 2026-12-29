# Stacking and sealing

Modules stack on top of each other, the bottom lip of a module engaging the O-ring groove of the module below. The
joint between two modules is sealed with an O-ring placed in the groove (see the
[module cross section](module-cross-section.md)):

- **O-ring groove**: ``2 mm`` wide, ``2.5 mm`` deep.
- **O-ring**: ``76 mm`` × ``2 mm`` (inner diameter × cross-section).
- **O-ring material**: silicone, ``50 Shore A`` (soft).

A module MUST be tested to ``IP67`` according to IEC 60529, assembled in a stack between the reference base and cover modules.
The water immersion test is performed with the lowest point of the stack ``1 m`` below the water surface, for
30 minutes.


## Reference base and cover modules

The reference base and cover modules close the stack for testing. Both are ``10 mm`` high
[base and cover modules](module-types.md), with a ``5 mm`` deep pocket of the inner compartment shape (``60 mm`` ×
``60 mm``, ``3 mm`` corner radii) milled out of the side facing the stack, leaving a ``5 mm`` thick plate:

- **Reference base**: closed bottom, O-ring groove on the top face, ``M4`` threaded mounting holes through the whole
  ``10 mm`` height.
- **Reference cover**: closed top, bottom lip on the bottom face, ``4.2 mm`` mounting holes counterbored from the top
  to ``8 mm`` diameter and ``4.4 mm`` depth, leaving ``5.6 mm`` of material under the screw heads.

The groove and the lip have the module dimensions (see the [module cross section](module-cross-section.md)).

![Reference base and cover modules, A-A section and section through a mounting hole](../assets/figures/reference-section.svg)

The FreeCAD models of the reference modules (``nwdaq-s2-ref-base.FCStd`` and ``nwdaq-s2-ref-cover.FCStd``) are
available in the ``drawings`` directory of the [specification repository](https://github.com/nwdaq/nwdaq-s2).
