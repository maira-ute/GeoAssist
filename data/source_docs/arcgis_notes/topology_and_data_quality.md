
# ArcGIS Pro Topology and Data Quality

## Document metadata

- Document ID: arcgis_topology_and_data_quality
- Software: ArcGIS Pro
- Language: English
- Source type: Original educational knowledge notes
- Category: Topology and data quality
- Review status: Pending technical review
- Content origin: AI-assisted original explanations

## 1. Spatial data quality

Spatial data quality describes how accurately,
consistently, and completely geographic data
represents its intended real-world phenomena.

Important dimensions of spatial data quality include:
- Positional accuracy.
- Attribute accuracy.
- Logical consistency.
- Completeness.
- Temporal accuracy.
- Thematic accuracy.

A dataset may have accurate coordinates but
incorrect attributes or incomplete coverage.

Data quality should be evaluated according to
the intended analytical or operational purpose.

## 2. Positional accuracy

Positional accuracy describes how closely the
stored geographic location corresponds to its
actual or accepted reference location.

Factors affecting positional accuracy include
survey methods, imagery resolution, digitizing
procedures, coordinate transformations, and
source data quality.

Coordinate precision is not equivalent to
positional accuracy.

A coordinate containing many decimal places
may still represent an inaccurate location.

## 3. Attribute accuracy

Attribute accuracy describes the correctness
of descriptive information associated with
geographic features.

For example, a building may have an accurate
footprint but an incorrect construction year
or building classification.

Attribute accuracy can be evaluated using
reference records, field observations, and
logical validation procedures.

## 4. Data completeness

Completeness describes whether the required
features and attributes are present.

Omission errors occur when required features
are missing.

Commission errors occur when unnecessary or
incorrect features are included.

Example:
A road dataset may omit newly constructed
roads or contain roads that no longer exist.

Completeness depends on the intended scope
and date of the dataset.

## 5. Logical consistency

Logical consistency describes whether data
conforms to its structural, spatial, and
attribute requirements.

Examples of logical inconsistencies include:
- Overlapping parcels where overlap is prohibited.
- Roads disconnected at intended intersections.
- Invalid attribute classifications.
- Missing relationship identifiers.
- Duplicate geographic features.

Logical consistency can be evaluated using
topology rules, attribute rules, domains,
and other validation procedures.

## 6. GIS topology

Topology describes spatial relationships
between geographic features.

Important topological relationships include:
- Connectivity.
- Adjacency.
- Containment.
- Intersection.
- Coincidence.

Topology helps determine whether geographic
features satisfy the spatial relationships
required by a data model.

For example, neighboring administrative
districts may be required to share boundaries
without unintended gaps or overlaps.

## 7. Geodatabase topology

Geodatabase topology is a mechanism for
defining and validating spatial relationships
between participating feature classes.

It is created within a feature dataset.

Participating feature classes share a common
spatial reference.

A topology contains participating datasets,
spatial rules, and information about detected
errors and accepted exceptions.

Geodatabase topology supports systematic
spatial data validation and editing.

## 8. Map topology

Map topology supports coordinated editing
of coincident feature geometry.

It can help maintain shared boundaries
when editing adjacent features.

Map topology does not provide the same
persistent rule-based validation framework
as geodatabase topology.

Use map topology for coordinated geometry
editing and geodatabase topology for
formal spatial integrity validation.

## 9. Creating geodatabase topology

A typical topology creation workflow includes:

Step 1: Create or identify a feature dataset.

Step 2: Prepare the participating feature classes.

Step 3: Confirm their spatial reference and
geometry quality.

Step 4: Create a topology.

Step 5: Add the participating feature classes.

Step 6: Configure appropriate topology rules.

Step 7: Validate the topology.

Step 8: Inspect and correct detected errors.

Step 9: Record legitimate exceptions.

Step 10: Validate the topology again.

Supported operations and licensing requirements
depend on the software and database configuration.

## 10. Topology rules

Topology rules define permitted or required
spatial relationships between features.

Rules should reflect the real-world meaning
and business requirements of the dataset.

For example, parcel polygons may be prohibited
from overlapping, while environmental protection
zones may legitimately overlap.

A topology rule that is appropriate for one
dataset may be inappropriate for another.

## 11. Must Not Overlap

The Must Not Overlap polygon topology rule
identifies overlapping areas between polygons
within the participating feature class or
configured subtype.

Example:
Land ownership parcels should not occupy
the same geographic area when the data model
requires mutually exclusive ownership units.

An overlap may indicate duplicate digitizing,
incorrect boundaries, or inconsistent source data.

Some datasets legitimately contain overlapping
polygons and should not use this rule.

## 12. Must Not Have Gaps

The Must Not Have Gaps polygon topology rule
identifies uncovered areas between polygons
intended to form continuous coverage.

Example:
Administrative districts intended to cover
an entire municipality should not contain
unintended internal gaps.

The outer boundary of the polygon coverage
can also produce a topology error under
this rule.

Such boundary errors may require appropriate
exception handling.

Intentional uncovered areas should be
distinguished from digitizing mistakes.

## 13. Must Be Covered By Feature Class Of

This polygon topology rule checks whether
features in one polygon dataset are covered
by polygons in another participating dataset.

Example:
Land-use polygons may be required to remain
within the combined coverage of municipal
boundary polygons.

The rule evaluates spatial coverage rather
than attribute agreement.

Additional attribute validation may be needed
to confirm that features belong to the
correct administrative unit.

## 14. Must Not Have Dangles

The Must Not Have Dangles line topology rule
identifies line endpoints that do not touch
another line from the applicable feature class
or subtype.

It is useful when line connectivity is required.

Example:
A disconnected endpoint at an intended road
intersection may indicate a digitizing error.

However, legitimate dead-end streets and
other intentional terminal locations can
also produce dangle errors.

Review each error according to the intended
network structure before correcting it.

## 15. Must Not Overlap for lines

The line Must Not Overlap rule identifies
line segments that occupy the same location
within the applicable feature class or subtype.

Overlapping road segments may represent
duplicate digitizing or redundant records.

Coincident lines may also be legitimate when
different real-world entities share a location.

The appropriate rule depends on the data model.

## 16. Must Not Self-Intersect

The Must Not Self-Intersect line topology rule
identifies locations where a line crosses
or overlaps itself.

Self-intersection may indicate incorrect
digitizing or an unintended geometry structure.

A self-intersecting line is not necessarily
incorrect for every application.

The intended feature representation determines
whether the geometry should be corrected.

## 17. Point and polygon relationships

Topology rules can evaluate relationships
between point and polygon features.

Example:
Building address points may be required to
fall within the relevant building polygons.

The Point Must Be Properly Inside Polygons
rule requires points to be inside polygons
rather than on their boundaries.

Different rules may be appropriate when
boundary locations are legitimate.

Spatial rules alone cannot verify whether
the point and polygon have matching
business identifiers.

## 18. Topology validation

Topology validation evaluates participating
features against configured spatial rules.

Validation identifies violations that require
inspection.

It does not automatically determine whether
every detected violation is a real-world error.

An analyst must evaluate the detected errors
and decide whether to correct them or record
them as legitimate exceptions.

Validation should be repeated after relevant
geometry modifications.

## 19. Dirty areas

Dirty areas identify portions of a geodatabase
topology that require validation.

Editing participating features can create
dirty areas because previously validated
spatial relationships may have changed.

A dirty area does not necessarily indicate
a topology error.

It indicates that the affected area needs
to be evaluated against topology rules.

After successful validation, the applicable
dirty areas are cleared and detected errors
can be inspected.

## 20. Topology errors and exceptions

A topology error is a detected violation
of a configured topology rule.

An exception is a rule violation that has
been reviewed and accepted as legitimate.

Example:
A dead-end street may violate a dangle rule
but represent a valid real-world feature.

Exceptions should be documented and used
only when justified.

Marking an error as an exception does not
correct the underlying geometry.

## 21. Cluster tolerance

Cluster tolerance is a distance used during
topology processing to evaluate nearby
coordinate locations.

Vertices within the applicable tolerance
may be adjusted during topology validation.

An excessively large tolerance can cause
unintended geometry changes or collapse
small geographic features.

Cluster tolerance should be selected with
consideration of spatial reference properties,
data precision, and analytical requirements.

Do not increase tolerance simply to eliminate
large numbers of topology errors.

## 22. Coordinate ranks

Geodatabase topology can use coordinate ranks
to represent the relative positional reliability
of participating feature classes.

Higher-ranked coordinates are generally treated
as more reliable during coordinate clustering.

A rank of 1 represents the highest coordinate
rank.

Coordinate ranks do not independently measure
or guarantee positional accuracy.

Rank selection should be based on reliable
information about source data quality.

## 23. Snapping

Snapping is an editing mechanism that helps
place vertices and features at existing
geometric locations.

Common snapping targets include:
- Vertices.
- Endpoints.
- Edges.
- Intersections.

Snapping can reduce unintended gaps,
overshoots, undershoots, and disconnected
features during digitizing.

Snapping settings should match the scale
and purpose of the editing task.

Snapping does not automatically correct
all existing topology errors.

## 24. Overshoots and undershoots

An overshoot occurs when a line extends
beyond its intended connection point.

An undershoot occurs when a line stops
before reaching its intended connection point.

Both can result from inaccurate digitizing
or unsuitable snapping settings.

Possible corrections include extending,
trimming, or moving line endpoints.

Corrections should be based on reliable
reference information rather than arbitrary
distance thresholds.

## 25. Sliver polygons

Sliver polygons are small or narrow polygons
that can result from slight differences
between overlapping boundaries.

They commonly appear after overlay operations
involving independently digitized datasets.

Slivers may distort area calculations,
feature counts, and thematic summaries.

However, not every small polygon is an error.

Use geometry, area, shape, attributes, and
source information to identify unintended
sliver polygons.

## 26. Geometry validity

Geometry validity concerns whether a feature
satisfies the geometric requirements of
its data format and processing framework.

Potential geometry problems include:
- Null geometry.
- Incorrect ring structure.
- Self-intersecting polygon boundaries.
- Empty geometry parts.
- Other unsupported geometry structures.

Invalid geometry can cause geoprocessing
failures or unreliable analytical results.

Geometry validity and topology consistency
are related but different concepts.

## 27. Check Geometry

The Check Geometry tool evaluates supported
feature datasets for geometry problems.

It produces a report identifying detected
issues and affected features.

Check Geometry is useful before spatial
overlay, data migration, and other operations
that depend on valid geometries.

The supported geometry checks depend on
the data source and validation method.

Check Geometry does not automatically
repair the detected problems.

## 28. Repair Geometry

The Repair Geometry tool attempts to correct
supported geometry problems.

It modifies the input dataset.

Depending on the geometry problem and tool
settings, repair may alter feature geometry
or remove records containing null geometry.

Create a backup before repairing important
datasets.

Compare feature counts and geometry properties
before and after repair.

Run geometry validation again to confirm
that the relevant problems were resolved.

## 29. Geometry validation versus topology validation

Geometry validation checks the internal
validity of individual feature geometries.

Topology validation checks configured spatial
relationships between or within features.

A polygon can have valid geometry while
incorrectly overlapping another polygon.

A line can have valid geometry while failing
to connect to an intended neighboring line.

Both validation approaches may be required
for reliable spatial data management.

## 30. Duplicate features

Duplicate features can occur through repeated
data imports, overlapping source datasets,
or incorrect editing procedures.

Duplicates may have identical geometry,
identical attributes, or both.

Find Identical can identify records with
matching values in selected fields, including
geometry where supported.

Delete Identical removes duplicate records
according to the selected comparison fields.

Review the results before deleting records
and retain a backup of important data.

Identical geometry does not always indicate
a duplicate real-world entity.

## 31. Attribute validation

Attribute validation checks whether descriptive
values satisfy data requirements.

Common validation checks include:
- Required fields are populated.
- Values use permitted classifications.
- Numeric values fall within valid ranges.
- Business identifiers are unique where required.
- Related records contain valid identifiers.
- Dates follow logical relationships.

Domains, subtypes, attribute rules, and
custom validation scripts can support
attribute quality management.

## 32. Attribute rules

Attribute rules provide configurable mechanisms
for calculating attribute values and enforcing
data integrity requirements.

They can use Arcade expressions to implement
supported business logic.

Attribute rules can evaluate attribute values,
geometry properties, and supported relationships
with other datasets.

Their availability and behavior depend on
the geodatabase type, software version,
rule configuration, and editing workflow.

## 33. Calculation attribute rules

Calculation rules automatically calculate
or update attribute values according to
configured expressions.

Example:
Calculate a feature classification from
other attribute values.

Calculation rules can reduce repetitive
manual data entry and improve consistency.

Immediate calculation rules evaluate during
configured editing events.

Batch calculation rules evaluate through
supported deferred evaluation workflows.

The appropriate rule type depends on
performance and data management requirements.

## 34. Constraint attribute rules

Constraint rules evaluate whether an edit
satisfies a defined condition.

An edit that violates an applicable constraint
rule can be rejected.

Example:
Prevent an inspection date from being earlier
than the installation date of an asset.

Constraint rules are useful for preventing
invalid data entry during supported editing
operations.

Complex expressions should be tested before
deployment into production datasets.

## 35. Validation attribute rules

Validation rules identify existing features
or records that violate defined conditions.

They are evaluated through supported
validation workflows.

Example:
Identify building records with missing
mandatory classification values.

Unlike constraint rules, validation rules
can identify problems after data has been
created or modified.

Detected errors should be reviewed,
corrected, and evaluated again.

## 36. Domains versus attribute rules

Domains define permitted attribute values
or ranges.

Attribute rules can implement more complex
conditions involving multiple fields,
geometry, or related records.

Example:
A domain can restrict building condition
to Good, Fair, or Poor.

An attribute rule can require an inspection
comment when the condition is Poor.

Use the simplest validation mechanism
that satisfies the business requirement.

## 37. Quality assurance and quality control

Quality assurance, or QA, focuses on
processes designed to prevent errors.

Quality control, or QC, focuses on
detecting and evaluating errors in data
and analytical outputs.

QA examples:
- Documented digitizing procedures.
- Standardized attribute schemas.
- Editing templates.
- Defined coordinate system requirements.

QC examples:
- Geometry validation.
- Topology validation.
- Attribute completeness checks.
- Comparison with reference datasets.

Both approaches are important for
maintaining reliable geographic information.

## 38. Practical workflow: parcel topology

Objective: Identify unintended gaps and
overlaps in a land parcel dataset.

Step 1: Create a backup of the parcel data.

Step 2: Verify the coordinate system.

Step 3: Check individual polygon geometry.

Step 4: Prepare a feature dataset and topology.

Step 5: Add the parcel feature class.

Step 6: Configure appropriate overlap and
gap rules according to the coverage model.

Step 7: Validate the topology.

Step 8: Inspect detected errors against
reliable cadastral reference information.

Step 9: Correct confirmed errors and
document legitimate exceptions.

Step 10: Validate again and summarize
remaining errors.

Do not automatically modify legal parcel
boundaries without appropriate authorization
and reliable reference information.

## 39. Practical workflow: road connectivity

Objective: Identify unintended disconnected
road segments.

Prepare the road line dataset and verify
geometry validity.

Configure appropriate line topology rules.

Validate the topology and inspect dangles
at intended road intersections.

Distinguish legitimate dead-end streets
from unintended disconnections.

Correct confirmed errors using suitable
editing and snapping tools.

Validate the modified features again.

Geometric connectivity alone does not
guarantee correct transportation network
behavior, because travel restrictions,
bridges, and grade separation may require
additional modeling.

## 40. Practical workflow: attribute quality

Objective: Validate a building inventory.

Identify mandatory fields and acceptable
classification values.

Check missing building identifiers.

Identify duplicate business identifiers.

Check building height and construction
year against defined valid ranges.

Verify classification codes against
the applicable domains.

Review relationships with inspection
records where applicable.

Generate an error report and document
the applied corrections.

Repeat the validation after corrections.

## 41. Data quality metrics

Data quality can be monitored using
quantitative indicators.

Attribute completeness rate:
Number of populated required values
divided by the number of expected values.

Geometry error rate:
Number of features with detected geometry
errors divided by the total feature count.

Duplicate record rate:
Number of records classified as unintended
duplicates divided by the total record count.

Topology error density:
Number of topology errors divided by
a defined area, feature count, or other
appropriate exposure measure.

The denominator and counting rules must
be documented for reproducible comparisons.

Topology errors and affected features
should not be treated as equivalent counts.

## 42. Common data quality mistakes

Mistake: Assuming that valid geometry
guarantees valid spatial relationships.

Mistake: Treating every topology error
as an actual real-world error.

Mistake: Increasing cluster tolerance
without evaluating geometry changes.

Mistake: Deleting all small polygons
without investigating their meaning.

Mistake: Repairing production datasets
without creating backups.

Mistake: Using Object IDs as permanent
business identifiers.

Mistake: Ignoring null attribute values.

Mistake: Assuming that visual inspection
alone guarantees data quality.

Mistake: Correcting data without documenting
the original problem and applied changes.

## 43. Data quality checklist

Verify the coordinate reference system.

Inspect positional and attribute accuracy.

Check geometry validity.

Identify unintended duplicate features.

Evaluate mandatory attribute completeness.

Check domains and subtype assignments.

Validate applicable attribute rules.

Validate applicable topology rules.

Review detected errors and exceptions.

Compare against reliable reference information.

Document corrections and remaining limitations.

Repeat validation after significant updates.

## 44. Scope and limitations

These notes provide general educational
guidance for ArcGIS Pro topology and
spatial data quality management.

They are original AI-assisted explanations
and are not official Esri documentation.

Topology rule availability, attribute rule
behavior, licensing requirements, and
validation workflows may vary according
to software version and database configuration.

The content requires independent technical
verification before use in production
data management workflows.
