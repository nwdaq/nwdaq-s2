# Mounting holes

Each module has four mounting holes, one in each corner ear (``NE``, ``NW``, ``SE`` and ``SW``), on a ``68 mm`` ×
``68 mm`` square pitch centred on the module (see the [module outline](module-outline.md)). The holes pass through the
whole height of the module. Their form depends on the [module type](module-types.md):

- **Base module**: ``M4`` threaded holes with at least ``10 mm`` of usable thread length (see
  [stack assembly](#stack-assembly)).
- **Intermediate module**: ``4.2 mm`` diameter through holes, as shown in the module outline.
- **Cover module**: ``4.2 mm`` diameter through holes, counterbored from the top for the ``DIN 912`` ``M4`` screw
  heads, so that the heads are sunk below the top face. A counterbore of ``8 mm`` diameter and ``4.4 mm`` depth is
  RECOMMENDED.

The holes of stacked modules are aligned, so the screws pass through all modules in the stack. The four screws hold
the whole assembly together and provide the force compressing the O-rings between the modules.


## Stack assembly

The stack is assembled with four socket head cap screws:

- **Type**: ``M4`` socket head cap screws, ISO 4762 (``DIN 912``), fully or partially threaded.
- **Material**: stainless steel, ``A4-70`` RECOMMENDED. ``A2-70`` MAY be used for modules not exposed to a corrosive
  environment.
- **Length**: the nominal screw length ``L`` (under the head) is the longest standard length, in ``5 mm`` steps,
  for which the thread engagement in the base module

  ``E = L − (H_cover − C) − ΣH_intermediate``

  does not exceed the usable thread length of the base module. ``H_cover`` is the height of the cover module, ``C``
  the depth of its counterbore and ``ΣH_intermediate`` the sum of the heights of all intermediate modules. With the
  minimum usable thread length of ``10 mm``, the engagement is then more than ``5 mm`` for any stack.

With a cover module height that is a multiple of ``5 mm`` and the RECOMMENDED ``4.4 mm`` deep counterbore, the
screw length is simply

``L = H_cover + ΣH_intermediate + 5 mm``

and the screw engages ``9.4 mm`` of the thread, regardless of the stack. For example, a stack of a ``10 mm`` cover
module, a ``20 mm`` and a ``15 mm`` intermediate module and a base module needs ``M4`` × ``50 mm`` screws. With a
``12 mm`` cover module instead, the screw heads seat ``7.6 mm`` above the cover module bottom face, the same
``50 mm`` screws are the longest that fit within the ``10 mm`` of thread and they engage ``7.4 mm``.

The O-rings are placed in the grooves and the modules are stacked from the base module up, with their ``W`` sides
aligned. The screws are inserted through the cover module and tightened crosswise until the module faces are in
contact; the O-ring compression is given by the groove geometry, not by the tightening torque. A tightening torque of
``2 Nm`` is RECOMMENDED.

