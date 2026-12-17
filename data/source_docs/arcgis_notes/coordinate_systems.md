
# ArcGIS Pro Coordinate Systems and Projections

## Document metadata

- Document ID: arcgis_coordinate_systems
- Software: ArcGIS Pro
- Language: English
- Source type: Original educational knowledge notes
- Category: Coordinate systems
- Review status: Pending technical review
- Content origin: AI-assisted original explanations

## 1. Coordinate reference systems

A coordinate reference system (CRS) defines how
coordinate values represent geographic locations.

Without a correctly defined coordinate system,
GIS software cannot reliably determine the real-world
location of geographic features.

A coordinate reference system provides information
about the coordinate framework, reference datum,
measurement units, and applicable projection.

Correct coordinate systems are essential for spatial
analysis, mapping, data integration, and measurement.

## 2. Geographic coordinate systems

A geographic coordinate system represents locations
using angular coordinates, typically latitude
and longitude.

Coordinates are commonly expressed in decimal
degrees or degrees, minutes, and seconds.

A geographic coordinate system includes a datum,
an ellipsoid, a prime meridian, and angular units.

WGS 84 is a widely used geographic coordinate
system associated with satellite positioning.

Angular coordinate differences should not be
directly interpreted as linear distances in meters.

The physical distance represented by a degree
of longitude varies with latitude.

## 3. Projected coordinate systems

A projected coordinate system represents geographic
locations on a two-dimensional plane.

It uses a map projection to transform geographic
coordinates into planar coordinates.

Projected coordinates are commonly expressed
in meters or feet.

Projected coordinate systems are useful for
regional mapping, engineering applications,
distance calculations, and area analysis.

Every map projection introduces some form of
distortion.

The appropriate projection depends on the study
area and the properties that must be preserved.

## 4. Geographic versus projected coordinates

Geographic coordinate systems use angular units.

Projected coordinate systems use linear units.

A geographic coordinate system is useful for
representing locations across the Earth.

A projected coordinate system is often more
appropriate for local or regional planar
measurements.

Neither coordinate system type is universally
more accurate than the other.

Accuracy depends on the intended application,
geographic extent, datum, projection, and
measurement method.

## 5. Ellipsoid

An ellipsoid is a mathematical approximation
of the shape of the Earth.

It provides a smooth reference surface for
geographic coordinate calculations.

Different ellipsoids have different dimensions
and flattening characteristics.

The ellipsoid is one component of a geographic
reference framework.

It should not be confused with the physical
terrain surface or the geoid.

## 6. Geodetic datum

A geodetic datum establishes a reference framework
for determining geographic positions.

It relates coordinate values to a representation
of the Earth.

Different datums can assign different coordinate
values to the same physical location.

Datasets using different datums may require
a geographic transformation before accurate
spatial integration.

Datum selection is particularly important in
surveying, engineering, and high-accuracy mapping.

## 7. Geoid and elevation

The geoid is a reference surface associated
with the Earth's gravity field.

It approximates global mean sea level in a
physical sense.

Ellipsoidal height is measured relative to
a reference ellipsoid.

Orthometric height is measured relative to
a gravity-related vertical reference surface.

These height values are not necessarily equal.

GNSS-derived elevations and existing elevation
datasets may require vertical transformations
before they can be combined accurately.

## 8. WGS 84

WGS 84 is a global geodetic reference system
widely used in navigation, GNSS positioning,
and geographic data exchange.

The commonly used geographic CRS identified
by EPSG:4326 represents latitude and longitude
in angular units.

WGS 84 geographic coordinates are suitable
for global location representation.

For local planar measurements, an appropriate
projected coordinate system may be preferable.

High-accuracy applications may require attention
to the specific datum realization and coordinate
epoch.

## 9. Web Mercator

Web Mercator is a projected coordinate system
widely used by online basemaps and web mapping
applications.

Its commonly used identifier is EPSG:3857.

Web Mercator provides a convenient framework
for displaying tiled web maps.

However, it introduces substantial area and
distance distortion, particularly at higher
latitudes.

Its coordinates are expressed in meters, but
planar measurements are not necessarily accurate
representations of ground distances.

Web Mercator should not automatically be selected
for precise area or engineering calculations.

## 10. Universal Transverse Mercator

Universal Transverse Mercator, or UTM, divides
most of the Earth into 60 longitudinal zones.

Each standard zone spans six degrees of longitude.

UTM uses a Transverse Mercator projection with
zone-specific parameters.

Coordinates are commonly represented as easting
and northing values in meters.

UTM is useful for many local and regional
mapping applications.

The appropriate UTM coordinate system depends
on longitude, hemisphere, datum, and study extent.

A study area covering several UTM zones may
require a different projection.

## 11. False easting and false northing

False easting and false northing are offsets
applied to projected coordinate values.

They help avoid negative coordinate values
within the intended projection area.

They are part of the projection definition
and do not represent physical movement of
geographic features.

UTM coordinate systems use a false easting
of 500,000 meters at the central meridian.

Southern hemisphere UTM systems also use
a false northing of 10,000,000 meters at
the equator.

## 12. Projection distortion

Representing the curved Earth on a flat surface
introduces distortion.

Distortion can affect:
- Area.
- Distance.
- Direction.
- Shape.
- Scale.

No single flat map projection preserves all
these properties everywhere.

Distortion generally varies across the
geographic extent of a projection.

Select a projection according to the analytical
objective rather than visual appearance alone.

## 13. Equal-area projections

Equal-area projections preserve relative area.

They are useful for applications such as:
- Land-use statistics.
- Environmental assessment.
- Population density mapping.
- Regional area comparisons.

Equal-area projections can distort shape,
angles, and distance.

Choose an equal-area projection appropriate
for the geographic extent of the study.

## 14. Conformal projections

Conformal projections preserve local angles
and local shape properties.

They are useful for many topographic,
navigation, and engineering mapping applications.

Conformal projections do not generally preserve
area.

Transverse Mercator is an example of a
conformal projection.

The suitability of a conformal projection
depends on its parameters and geographic extent.

## 15. Equidistant projections

Equidistant projections preserve specified
distance relationships.

They do not preserve every distance between
every pair of locations.

For example, a projection may preserve
distances from a particular central point.

An equidistant projection should be selected
according to the specific distance relationship
required by the analysis.

## 16. Spatial reference in ArcGIS Pro

A spatial reference describes the coordinate
framework associated with a geographic dataset.

In a geodatabase, spatial reference properties
can also include coordinate resolution, tolerance,
and coordinate domains.

These properties affect how coordinate values
are stored and how supported spatial operations
handle geometric relationships.

Coordinate resolution and tolerance should
not be confused with survey accuracy.

Inspect dataset properties to identify its
stored spatial reference.

## 17. Define Projection

The Define Projection tool assigns or corrects
the coordinate system information associated
with a dataset.

It does not transform the existing coordinate
values into a different coordinate system.

Use Define Projection when:
- A dataset has an unknown coordinate system.
- Its stored coordinate system is incorrect.
- The actual coordinate system is known.

Do not assign a coordinate system merely
because it makes the dataset appear closer
to the expected location.

The correct original coordinate system must
be established using reliable information.

## 18. Project

The Project tool transforms vector feature
coordinates from one coordinate system into
another and creates an output dataset.

Unlike Define Projection, Project changes
the numerical coordinate values.

The input dataset must have a correctly
identified coordinate system.

A geographic transformation may be required
when the input and output geographic datums
differ.

Example:
Convert building footprints from WGS 84
geographic coordinates into an appropriate
UTM coordinate system.

## 19. Define Projection versus Project

Define Projection changes coordinate system
information without transforming coordinates.

Project transforms coordinate values into
another coordinate system.

Example:
A dataset contains longitude and latitude
values but has an unknown spatial reference.

First establish the actual geographic CRS.
Use Define Projection to assign that CRS.

Then use Project if a projected coordinate
system is required for subsequent analysis.

Using Define Projection instead of Project
can cause incorrect feature locations.

## 20. Project Raster

Project Raster transforms raster data into
a different coordinate system.

Raster reprojection requires resampling because
the output grid generally differs from the
original grid.

Common resampling methods include:
- Nearest neighbor.
- Bilinear interpolation.
- Cubic convolution.

Nearest neighbor is commonly used for
categorical raster data.

Bilinear and cubic methods are commonly used
for continuous raster data.

The choice of method affects output values
and should match the nature of the dataset.

## 21. Geographic transformations

A geographic transformation converts coordinates
between different geographic reference systems.

It is commonly required when datasets use
different geodetic datums.

Transformation methods differ in accuracy,
geographic applicability, and data requirements.

Some transformations require additional
grid-based correction files.

Select a transformation based on the source
and target coordinate systems, geographic
area, and required accuracy.

A transformation suitable for one region
may be inappropriate for another region.

## 22. On-the-fly projection

ArcGIS Pro can display layers with different
defined coordinate systems in a common map
coordinate system.

This behavior is commonly called on-the-fly
projection.

It changes how features are displayed without
necessarily changing the stored source coordinates.

Layers appearing aligned in a map does not
prove that their original coordinate systems
are identical.

For reproducible analysis, verify the coordinate
systems and applicable transformations used
during geoprocessing.

## 23. Map coordinate system versus layer coordinate system

The map coordinate system determines the
coordinate framework used for map display.

The layer's source coordinate system describes
how its underlying coordinates are stored.

Changing the map coordinate system does not
automatically reproject every source dataset.

A layer can be displayed in a coordinate
system different from its stored spatial
reference.

Changing the actual stored coordinates requires
an appropriate data transformation workflow.

## 24. EPSG codes

EPSG codes are identifiers for registered
coordinate reference systems and related
geodetic definitions.

Examples:
- EPSG:4326: WGS 84 geographic CRS.
- EPSG:3857: WGS 84 / Pseudo-Mercator.
- EPSG:32643: WGS 84 / UTM zone 43N.
- EPSG:32644: WGS 84 / UTM zone 44N.
- EPSG:32645: WGS 84 / UTM zone 45N.

An EPSG code helps identify a specific
coordinate reference system unambiguously.

Coordinate systems with similar names may
have different datums or projection parameters.

Always verify the complete CRS definition
when working with high-accuracy data.

## 25. Coordinate systems in Kazakhstan

Kazakhstan covers a large geographic extent
and spans multiple UTM zones.

Different projects may use different geographic
datums, projected coordinate systems, or
local engineering coordinate frameworks.

For example, Almaty is located within the
standard geographic extent of UTM zone 43N.

WGS 84 / UTM zone 43N has EPSG code 32643.

This may be suitable for certain local
mapping and analysis tasks around Almaty.

However, the correct coordinate system must
be selected according to project requirements,
source data, applicable standards, and
accuracy requirements.

A single UTM zone is not necessarily
appropriate for nationwide analysis.

## 26. Coordinate units

Geographic coordinates commonly use degrees.

Projected coordinates commonly use meters
or feet.

Area measurements may use square meters,
hectares, square kilometers, or other units.

Distance measurements may use meters,
kilometers, feet, or other units.

Incorrect assumptions about coordinate units
can produce substantial measurement errors.

Always inspect the coordinate system and
measurement units before interpreting results.

## 27. Planar and geodesic measurements

Planar measurements calculate distances
and areas on a projected coordinate plane.

Geodesic measurements account for the curved
reference surface of the Earth.

Planar calculations can be appropriate for
local analysis using a suitable projection.

Geodesic calculations are often useful for
large geographic extents or analyses crossing
projection zones.

The appropriate method depends on the
geographic extent and accuracy requirements.

A projected coordinate system does not
automatically guarantee accurate measurements.

## 28. Unknown coordinate systems

An unknown coordinate system means that
the dataset lacks sufficient spatial reference
information.

It does not necessarily mean that the
coordinate values are invalid.

Possible sources of information include:
- Original data provider.
- Survey documentation.
- Project metadata.
- Associated datasets.
- Known control points.

Coordinate ranges can help identify possible
coordinate systems but cannot reliably prove
the correct datum or projection.

Do not guess the coordinate system solely
from the appearance of the dataset.

## 29. Troubleshooting shifted layers

Unexpected displacement between layers can
result from:
- Incorrectly defined coordinate systems.
- Missing geographic transformations.
- Incorrect transformation selection.
- Different datum realizations.
- Georeferencing errors.
- Inaccurate source coordinates.
- Incorrect coordinate units.

First inspect the spatial reference of each
dataset.

Then verify whether the stored coordinates
are consistent with their declared systems.

Check the geographic transformation used
for display or processing.

Compare the datasets against reliable
reference features or control points.

Reprojecting incorrectly defined data does
not correct the original definition error.

## 30. Georeferencing

Georeferencing establishes a spatial relationship
between an image or dataset and known
geographic coordinates.

It is commonly used for scanned maps,
historical aerial photographs, and images
without reliable spatial referencing.

Control points connect identifiable locations
in the source image to corresponding
reference locations.

A transformation model estimates the spatial
relationship between the source and reference.

Control point distribution, reference accuracy,
and transformation choice affect the result.

A low residual error alone does not guarantee
accurate georeferencing throughout the image.

Independent control points can help assess
georeferencing quality.

## 31. Raster alignment

Raster datasets used together in cell-based
analysis should have compatible spatial
reference and grid properties.

Important properties include:
- Coordinate system.
- Cell size.
- Grid origin.
- Cell alignment.
- Processing extent.
- NoData values.

Rasters with the same coordinate system
and cell size may still have different
grid alignment.

The Snap Raster environment helps align
supported raster outputs to a reference grid.

Resampling may be required when raster
resolution or alignment changes.

## 32. XY resolution and XY tolerance

XY resolution describes the coordinate
storage precision of a spatial dataset.

XY tolerance defines a distance used by
certain supported spatial operations when
evaluating coordinate relationships.

These properties influence geometry processing
and coordinate storage behavior.

They are not direct measures of the positional
accuracy of the original geographic data.

Inappropriately large tolerance values can
cause unintended geometry changes during
supported operations.

Default values should not be changed without
understanding the consequences.

## 33. Vertical coordinate systems

A vertical coordinate system defines how
height or depth values are referenced.

Horizontal and vertical coordinate systems
describe different aspects of geographic
position.

Two elevation datasets may use compatible
horizontal coordinate systems but different
vertical reference systems.

Combining such datasets without accounting
for vertical reference differences can
produce systematic elevation errors.

Vertical transformations may require
additional reference data and software support.

## 34. Practical workflow: preparing datasets for analysis

Objective: Prepare multiple vector datasets
for a regional spatial analysis.

Step 1: Inspect the spatial reference of
each input dataset.

Step 2: Confirm that each spatial reference
correctly describes the stored coordinates.

Step 3: Identify the geographic extent and
measurement requirements of the analysis.

Step 4: Select an appropriate common
projected coordinate system.

Step 5: Determine whether geographic
transformations are required.

Step 6: Project datasets where necessary.

Step 7: Compare output locations against
reliable reference information.

Step 8: Record the coordinate systems,
transformations, and processing settings.

## 35. Practical workflow: calculating parcel areas

Objective: Calculate reliable land parcel
areas in hectares.

Verify the source coordinate system and
geometry quality.

Choose an appropriate area calculation method.

For planar area calculations, select a
projected coordinate system suitable for
the study area.

Alternatively, use a supported geodesic
area calculation where appropriate.

Calculate area in the required units.

One hectare equals 10,000 square meters.

Validate representative results against
reliable reference measurements.

Do not assume that an area calculated
in Web Mercator represents accurate
ground area.

## 36. Practical workflow: importing GPS coordinates

Objective: Create point features from a
table containing GPS coordinates.

Identify the coordinate reference system
used by the original measurements.

Verify that longitude and latitude values
are assigned to the appropriate coordinate
fields.

For a conventional longitude-latitude table,
longitude corresponds to X and latitude
corresponds to Y.

Use a supported XY table conversion tool
with the correct input coordinate system.

Inspect the resulting point locations.

Project the output features if another
coordinate system is required.

## 37. Common coordinate system mistakes

Mistake: Assigning a new projection using
Define Projection when coordinates need
to be transformed.

Mistake: Assuming that all datasets with
meter-based coordinates provide accurate
planar measurements.

Mistake: Using Web Mercator for precise
area calculations without considering
distortion.

Mistake: Ignoring geographic datum differences.

Mistake: Selecting a UTM zone without
checking the geographic location.

Mistake: Assuming that visual alignment
proves coordinate system compatibility.

Mistake: Confusing longitude and latitude
when importing coordinate tables.

Mistake: Treating coordinate precision
as equivalent to positional accuracy.

Mistake: Combining elevation datasets
without checking vertical reference systems.

## 38. Coordinate system selection checklist

Identify the geographic extent.

Determine the required analytical measurements.

Identify the source coordinate systems.

Check horizontal and vertical datums.

Evaluate acceptable distortion.

Select appropriate projection parameters.

Determine required geographic transformations.

Verify measurement units.

Validate representative output locations
and measurements.

Document all coordinate system decisions.

## 39. Scope and limitations

These notes provide general educational
guidance for coordinate systems and
projections in ArcGIS Pro.

They are original AI-assisted explanations
and are not official Esri documentation.

Supported transformations, software behavior,
tool parameters, and coordinate system
definitions may vary by version and configuration.

Local surveying standards and project-specific
coordinate reference requirements must be
verified independently.

The content requires technical review before
use in production or high-accuracy workflows.
