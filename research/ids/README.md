# research/ids: the CJKVI IDS database (GPL)

`ids.txt` is the CJKVI IDS database, copied unchanged (the file's own header: "Copyright (c) 2014-2017 CJKVI Database
/ Based on CHISE IDS Database"), from https://github.com/cjkvi/cjkvi-ids. Each line gives a character and its
Ideographic Description Sequences (how it is built from parts, in today's shape).

**Licence: this folder alone is under the GNU General Public License**, not under the project's licences
(see `LICENSE.md` at the root). The cjkvi-ids README says: "'ids.txt' is derived from CHISE project. License
follows their terms." The CHISE IDS package (http://www.chise.org/, https://gitlab.chise.org/CHISE/ids) is
"free software; you can redistribute it and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation; either version 2, or (at your option) any later version." The text of
the GPL version 2 is in `COPYING`. CHISE credits: the development was supported by the "Exploratory Software
Project" of the Information-technology Promotion Agency, Japan; some data are derived and expanded from the CDP
database of C.C. Hsieh and his team at Academia Sinica, Taipei.

Use: the generator (`generator/src/charblocks/components.rs`) reads it to write the line "Pela forma de hoje (sem
olhar as formas antigas), X está também em: …" of the component pages (the `@COMPONENTS@` marker): our characters
whose character contains X in today's shape, every variant of the IDS, recursively. Modern shapes only: a part may
come from another drawing (艹 in 萬 is the scorpion's pincers).
