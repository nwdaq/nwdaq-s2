======================================
nwDaq-S2 stacked module platform
======================================

The nwDaq-S2 is a stacked module platform designed to house remote data acquisition and logging devices.


Building
==================

The specification is authored in Markdown in ``doc/`` and built with `Zensical <https://zensical.org/>`_
into a browsable HTML site, and with pandoc + WeasyPrint (driven by the ``SConstruct``) into a single PDF.
Required: ``pandoc``, ``qrencode`` and the Python packages listed in ``requirements.txt``.

.. code-block:: sh

   python3 -m venv venv && . venv/bin/activate
   pip install -r requirements.txt

   zensical build   # HTML site in build/
   zensical serve   # ... or a live preview
   scons pdf        # single PDF in out/<version>/nwdaq-s2-<version>-doc.pdf
   scons doc        # both the HTML site and the PDF

The published HTML version is available at https://doc.nwdaq.com/s2/.



Copying
====================

© 2024-2026 Marek Koža <qyx@krtko.org>

This work is licensed under Creative Commons Attribution-ShareAlike 4.0 International.
To view a copy of this license, visit https://creativecommons.org/licenses/by-sa/4.0/


