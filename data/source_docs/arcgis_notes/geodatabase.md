
# ArcGIS Pro Geodatabase

## Document metadata

- Document ID: arcgis_geodatabase
- Software: ArcGIS Pro
- Language: English
- Source type: Original educational knowledge notes
- Category: Geodatabase management
- Review status: Pending technical review
- Content origin: AI-assisted original explanations

## 1. Geodatabase fundamentals

A geodatabase is a data storage and management
framework for geographic information.

It supports spatial datasets, nonspatial tables,
attribute constraints, relationships, and advanced
data management capabilities.

Unlike a collection of independent spatial files,
a geodatabase provides mechanisms for organizing
related datasets and maintaining data integrity.

The appropriate geodatabase type depends on data
volume, editing requirements, collaboration,
security, and system architecture.

## 2. File geodatabase

A file geodatabase stores geographic datasets
inside a folder with a .gdb extension.

It can contain feature classes, feature datasets,
tables, raster datasets, domains, relationship
classes, and other supported geodatabase objects.

File geodatabases are commonly used for local
GIS analysis, project data management, and
intermediate geoprocessing outputs.

They are not designed for enterprise-level
concurrent editing.

Manage file geodatabase contents through supported
GIS tools rather than manually modifying their
internal files.

## 3. Mobile geodatabase

A mobile geodatabase stores geographic information
in a SQLite-based database file.

It is useful for portable data storage and
supported mobile or disconnected workflows.

Its supported capabilities differ from those of
file and enterprise geodatabases.

The suitability of a mobile geodatabase depends
on application compatibility and data management
requirements.

## 4. Enterprise geodatabase

An enterprise geodatabase stores geographic data
in a supported relational database management system.

It provides capabilities for centralized data
management, database permissions, multiuser
workflows, and supported versioning configurations.

Enterprise geodatabases are commonly used by
organizations that manage large or shared
geographic datasets.

Database administration, security, backups,
performance monitoring, and user privileges are
important operational considerations.

## 5. Feature class

A feature class is a collection of geographic
features sharing a common geometry type,
attribute schema, and spatial reference.

Common geometry types include:
- Point.
- Multipoint.
- Polyline.
- Polygon.
- Multipatch.

For example, a building footprint feature class
contains polygon geometries and attributes
describing individual buildings.

A road feature class typically contains polyline
geometries and road-related attributes.

Different geometry types generally require
separate feature classes.

## 6. Feature dataset

A feature dataset organizes related feature
classes that share a common spatial reference.

Feature datasets support the organization of
spatially related data and certain advanced
geodatabase capabilities, such as topology.

Example:
A transportation feature dataset may contain
road lines, railway lines, and station points.

A feature dataset is not equivalent to a single
feature class. It is a container for related
geographic datasets.

Feature classes can also exist independently
at the geodatabase root level.

## 7. Standalone table

A standalone table stores records and attributes
without requiring geographic geometry.

Examples include:
- Population statistics.
- Inspection records.
- Equipment inventories.
- Administrative reference codes.

Standalone tables can be associated with spatial
features using attribute joins or relationship
classes.

A reliable identifier is important when connecting
tabular records to geographic features.

## 8. Attribute fields

Attribute fields store descriptive information
about geographic features or table records.

Common field types include:
- Text.
- Short integer.
- Long integer.
- Float.
- Double.
- Date.
- GUID.
- Object ID.

Additional field types may be available depending
on the software version and data source.

Field types should match the intended meaning
and precision of the stored values.

Identifiers containing leading zeros are often
better represented as text rather than numbers.

## 9. Object ID

An Object ID is a system-managed identifier
used to distinguish records within a dataset.

Object IDs are important for feature selection,
record access, and internal dataset management.

Object ID values should not be treated as
permanent business identifiers across exports,
data migrations, or dataset reconstruction.

For persistent relationships between datasets,
use a suitable stable identifier.

## 10. Global ID and GUID

A Global ID is a geodatabase-managed globally
unique identifier associated with a record.

Global IDs are useful in workflows requiring
persistent feature identification, relationships,
replication, or synchronization.

A GUID field stores globally unique identifier
values but is not necessarily populated
automatically in the same way as a Global ID.

Preserving identifiers during data migration
requires appropriate tools and settings.

## 11. Attribute domains

An attribute domain defines acceptable values
for an attribute field.

Domains improve data consistency by restricting
the values available during supported editing
workflows.

Two common domain types are coded value domains
and range domains.

Domains help prevent inconsistent spelling,
invalid classifications, and inappropriate
numeric values.

Domain enforcement depends on the editing
method and applicable validation mechanisms.

## 12. Coded value domains

A coded value domain defines a collection of
permitted codes and their descriptions.

Example: Building condition.

Code 1: Good.
Code 2: Fair.
Code 3: Poor.
Code 4: Unknown.

The database stores the code, while supported
interfaces can display its descriptive label.

Coded value domains are useful for standardized
classification and categorical attributes.

The stored code and displayed description should
not be confused when writing queries or scripts.

## 13. Range domains

A range domain defines an acceptable minimum
and maximum value for a supported field type.

Example: A percentage field may have a valid
range from 0 to 100.

Range domains are useful for numeric measurements
and other values with defined limits.

A range domain cannot represent every possible
business rule. More complex validation may
require additional mechanisms.

## 14. Subtypes

Subtypes classify records within a feature
class or table into logical categories using
an integer subtype field.

For example, a road feature class may contain
subtypes for highways, local roads, and
service roads.

Different subtypes can have different default
attribute values and assigned domains.

Subtypes allow related feature categories to
share one dataset while supporting different
data entry requirements.

Subtypes do not create separate feature classes.

## 15. Domains versus subtypes

Domains define acceptable attribute values.

Subtypes classify features into logical
categories within a dataset.

A subtype can determine which domain or default
value applies to a particular field.

Example:
A road subtype identifies whether a feature
represents a highway or local road.

A speed limit domain constrains the acceptable
speed values associated with that road category.

Domains and subtypes can be used together
to improve data integrity.

## 16. Default attribute values

Default values provide initial attribute values
when new records are created through supported
editing workflows.

Example:
A newly created inspection record may receive
a default status of Pending.

Default values can reduce repetitive data entry
and improve consistency.

A default value is not necessarily a validation
rule. Users may be able to change it unless
additional restrictions apply.

## 17. Relationship classes

A relationship class defines a persistent
association between records in geodatabase
datasets.

Relationships are commonly established through
matching identifier fields.

Example:
A building feature class can be related to
a table containing building inspection records.

One building may have multiple inspection records.

Relationship classes support structured navigation
between related records and can provide additional
relationship behavior.

## 18. Relationship cardinality

Cardinality describes how many records in one
dataset can be associated with records in another.

One-to-one:
One record is associated with at most one
corresponding record.

One-to-many:
One record can be associated with multiple
related records.

Many-to-many:
Multiple records can be associated with multiple
records in another dataset.

Many-to-many relationships require an intermediate
association structure.

Choose cardinality according to the actual
business relationship between the entities.

## 19. Simple and composite relationships

A simple relationship generally connects records
that can exist independently.

A composite relationship represents a stronger
dependency between origin and destination objects.

For example, an inspection record may be modeled
as dependent on a parent asset.

Composite relationship behavior can affect
related records when an origin record is deleted.

Relationship type should be selected carefully
to avoid unintended deletion or modification
of related information.

## 20. Relationship classes versus joins

An attribute join combines or presents attributes
from datasets using matching field values.

A relationship class stores a persistent
relationship definition within the geodatabase.

Joins are useful for analysis, visualization,
and attribute enrichment.

Relationship classes are useful for managing
related records over time.

Example:
A population table can be joined to district
polygons for thematic mapping.

A building can be related to multiple inspection
records using a relationship class.

## 21. Attachments

Attachments associate files with geographic
features or table records.

Examples include:
- Inspection photographs.
- Site sketches.
- Survey documents.
- Maintenance reports.

Geodatabase attachments use supporting tables
and relationship mechanisms.

Attachment storage can significantly increase
database size.

Data export and migration workflows should be
checked to ensure required attachments and
relationships are preserved.

## 22. Spatial indexes

A spatial index helps locate geographic features
efficiently during supported spatial queries.

Spatial indexes can improve operations involving
feature selection, spatial relationships,
and geographic searches.

Their implementation depends on the data source
and database technology.

An index does not correct invalid geometry
or inaccurate geographic coordinates.

## 23. Attribute indexes

An attribute index can improve the performance
of queries involving indexed attribute fields.

Frequently queried identifiers and join fields
may benefit from indexing.

Indexes require storage and maintenance.

Creating unnecessary indexes can increase
database maintenance and editing overhead.

Index selection should reflect actual query
patterns and database requirements.

## 24. Schema locks

A schema lock protects dataset structure while
the dataset is being accessed or modified.

Schema locks can prevent operations such as
adding fields, deleting datasets, or changing
geodatabase definitions.

Common causes include:
- Active editing sessions.
- Open attribute tables.
- Other applications accessing the data.
- Running Python scripts.
- Active database connections.

Resolve schema locks by safely closing relevant
sessions and releasing dataset references.

Do not manually delete internal geodatabase
files to bypass locking mechanisms.

## 25. Null values

A null value represents missing or undefined
attribute information.

Null is different from zero, an empty string,
or a classification such as Unknown.

Example:
A null building height indicates that the
height is not available.

A height of zero is a stored numeric value.

Distinguishing missing information from valid
measurements is important for analysis and
statistical calculations.

## 26. Field names and aliases

A field name is the actual identifier used
to reference a database field.

A field alias is a descriptive label displayed
in supported GIS interfaces.

Example:
Field name: BLDG_HEIGHT
Field alias: Building Height in Meters

Queries and Python scripts generally require
the actual field name.

Aliases improve readability without necessarily
changing the underlying database schema.

## 27. Data migration

Data migration transfers datasets between
storage systems or database environments.

Before migration, identify:
- Geometry types.
- Coordinate systems.
- Field names and field types.
- Domains and subtypes.
- Relationship classes.
- Attachments.
- Global IDs.
- Validation rules.

A simple feature export may not preserve every
advanced geodatabase capability.

Validate the migrated data using record counts,
geometry checks, attribute summaries, and
relationship integrity checks.

## 28. Practical workflow: building inventory

Objective: Create a structured building
inventory geodatabase.

Step 1: Create a file geodatabase.

Step 2: Create a polygon feature class
for building footprints.

Step 3: Define an appropriate spatial reference.

Step 4: Add fields for building identifier,
building use, construction year, and condition.

Step 5: Create coded value domains for
building use and condition.

Step 6: Assign domains to the relevant fields.

Step 7: Configure default values where useful.

Step 8: Add stable identifiers and validate
the attribute schema.

Step 9: Load existing building data.

Step 10: Inspect geometry and attribute quality.

## 29. Practical workflow: asset inspections

Objective: Manage repeated inspections of
geographic assets.

Create a feature class representing asset
locations and a standalone inspection table.

Assign each asset a stable identifier.

Store inspection date, condition, inspector,
and observations in the inspection table.

Establish a one-to-many relationship between
assets and inspection records.

This design allows multiple inspections to
be associated with one asset without
duplicating its geographic geometry.

Attachments can be used for inspection
photographs when supported by the workflow.

## 30. Common geodatabase problems

Invalid attribute values:
Check domains, subtypes, field types, and
data loading procedures.

Missing related records:
Check relationship keys, identifier values,
cardinality, and migration settings.

Schema modification failure:
Check active connections and schema locks.

Unexpected duplicate records:
Review business identifiers and data
loading procedures.

Slow attribute queries:
Review indexes, query design, and database
performance.

Lost attachments:
Check whether the selected migration or
export method preserves attachments.

Incorrect spatial reference:
Verify the stored coordinate system and
the actual coordinate values.

## 31. Geodatabase design best practices

Design the database according to real
business entities and their relationships.

Use consistent naming conventions.

Choose appropriate field types and lengths.

Use stable identifiers for important
business relationships.

Apply domains and subtypes where they
improve data consistency.

Avoid unnecessary duplication of geographic
features and attribute records.

Document the data model, coordinate systems,
field definitions, and validation requirements.

Test the database design using representative
data before deploying it into production.

Maintain appropriate backup and recovery
procedures.

## 32. Scope and limitations

These notes provide general educational
guidance for ArcGIS Pro geodatabase management.

They are original AI-assisted explanations
and are not official Esri documentation.

Supported capabilities, field types, licensing,
database behavior, and tool parameters may
vary by software version and configuration.

The content requires technical verification
before use in production database design
or administration.
