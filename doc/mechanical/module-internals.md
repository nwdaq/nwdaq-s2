# Module internals

The inner compartment of the module is left to the implementer. The implementer is free to decide how the
components of the module are mounted inside it, for example by:

- keeping some of the material inside the compartment unmilled, forming bosses, ribs, shelves or pockets holding a
  PCB or other components,
- using inserts of any kind (threaded, heat-set, press-fit, ...) for screwing the components to the module,
- fastening the components by self-tapping screws, clips or adhesive.

The module internals MUST NOT affect the parts of the module shared by all modules: the outline, the top and the
bottom faces, the O-ring groove, the bottom lip, the mounting holes and the position of the
[stacking connector](stacking-connector.md). Material kept unmilled inside the
compartment MUST stay within the module height, so that it does not interfere with the modules stacked above and
below.
