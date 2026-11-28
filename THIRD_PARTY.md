# Attribution

Original project code is Apache-2.0. The benchmark references pinned repairs and tests
from these independent projects, without claiming affiliation or endorsement:

- [more-itertools](https://github.com/more-itertools/more-itertools), MIT license.
- [humanize](https://github.com/python-humanize/humanize), MIT license.
- [pytest-testmon](https://github.com/tarpas/pytest-testmon), MIT licensed comparator,
  installed separately and not redistributed in the wheel.
- [pytest](https://github.com/pytest-dev/pytest), MIT license.
- [Coverage.py](https://github.com/coveragepy/coveragepy), Apache-2.0 license.

Upstream source trees and commit histories are downloaded only into local scratch
directories, not vendored into this repository. Public evidence identifies upstream
commits, test IDs and observed failure excerpts. Each repository's original license
and authorship remain available at the linked source; this project's license does
not relicense third-party material.
The applicable upstream MIT copyright and permission notices are reproduced in
[licenses](licenses) for the excerpts retained in failure records. Their contents
were checked against every pinned repair commit.

Packaging uses Hatchling; development checks use Ruff. Humanize's time tests use
freezegun. All dependency versions used in the experiment are recorded in the protocol.
