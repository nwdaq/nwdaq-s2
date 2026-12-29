# Module sizes

Modules of the same [type](module-types.md) differ in their height only. The height of an intermediate module
(without the bottom lip) MUST be a multiple of ``5 mm``, with ``10 mm`` being the lowest module. The available heights
are therefore ``10 mm``, ``15 mm``, ``20 mm``, ``25 mm`` and so on. The height is chosen by the implementer according
to the components the module contains.

The base and cover modules are not limited to multiples of ``5 mm``, their height MAY be any value of at least
``10 mm``. The ``M4`` thread in the base module is at least ``10 mm`` long and the screws are available in ``5 mm``
steps, so a screw length can be found for any stack (see [stack assembly](mounting-holes.md#stack-assembly)).

The height of the module body is also its stacking pitch. The height of a stack is the sum of the heights of its
modules, as the bottom lips are hidden in the O-ring grooves of the modules below and the base module at the bottom
of the stack has no lip.

All other dimensions, including the O-ring groove, the bottom lip and the mounting holes, are the same for all
module heights.
