
# ArcGIS Pro Spatial Analysis

## Document metadata

- Document ID: arcgis_spatial_analysis
- Software: ArcGIS Pro
- Language: English
- Source type: Original educational knowledge notes
- Category: Spatial analysis
- Review status: Pending technical review
- Content origin: AI-assisted original explanations

## 1. Spatial analysis fundamentals

Spatial analysis examines geographic locations,
patterns, relationships, and processes to
answer questions and support decisions.

Spatial analysis can involve vector data,
raster data, attribute tables, statistical
methods, and geographic models.

The appropriate analytical method depends on
the research question, input data, geographic
extent, and required accuracy.

A successful analysis requires both correct
technical execution and meaningful interpretation.

## 2. Vector and raster analysis

Vector analysis operates on geographic
features represented by points, lines,
and polygons.

Raster analysis operates on geographic
information represented by a grid of cells.

Vector analysis is commonly used for
discrete geographic objects, boundaries,
and spatial relationships.

Raster analysis is commonly used for
continuous surfaces, environmental modeling,
terrain analysis, and cell-based calculations.

Some analytical problems can be solved
using either representation.

## 3. Raster cells and resolution

A raster consists of cells arranged
in rows and columns.

Each cell stores a value representing
a geographic property or classification.

Spatial resolution describes the ground
dimensions represented by raster cells.

Smaller cells provide finer spatial
sampling but increase storage and
processing requirements.

Increasing raster resolution through
resampling does not create new reliable
information about the original phenomenon.

## 4. Continuous and categorical rasters

Continuous rasters represent quantities
that can vary across geographic space.

Examples include elevation, temperature,
rainfall, and estimated pollution levels.

Categorical rasters represent discrete
classes or categories.

Examples include land cover, soil types,
and geological classifications.

The raster data type influences the
appropriate interpolation, resampling,
and statistical methods.

## 5. NoData values

NoData represents cells without a valid
or available raster value.

NoData is different from zero.

For example, zero rainfall represents
a measurement of no rainfall, while
NoData indicates missing information.

NoData handling varies between analytical
tools and calculation methods.

Replacing NoData with zero without
scientific justification can bias results.

## 6. Raster environment settings

Important raster processing settings include:
- Output coordinate system.
- Cell size.
- Snap raster.
- Processing extent.
- Mask.

These settings influence the geometry
and coverage of output raster grids.

Not every tool honors every environment
setting.

Record the relevant settings when
reproducible analysis is required.

## 7. Snap Raster

Snap Raster helps align the output raster
grid with a reference raster grid.

It is particularly useful when several
rasters will be combined in cell-based
calculations.

Rasters can have the same coordinate
system and cell size but different
cell alignment.

Snap Raster does not independently
ensure that all other raster properties
are compatible.

## 8. Raster resampling

Resampling estimates cell values when
a raster grid changes.

Resampling may be required during
reprojection, resolution changes,
or grid alignment.

Common methods include nearest neighbor,
bilinear interpolation, and cubic
convolution.

The selected method should reflect
the meaning of the raster values.

## 9. Nearest neighbor resampling

Nearest neighbor assigns the value
of a nearby original raster cell
to an output cell.

It preserves original categorical
values without averaging classes.

It is commonly used for land-cover
rasters and other classified datasets.

Nearest neighbor can produce a
blocky appearance when applied
to continuous surfaces.

## 10. Bilinear and cubic resampling

Bilinear interpolation estimates output
values using four neighboring input cells.

Cubic convolution uses a larger
neighborhood to estimate output values.

Both methods are commonly used for
continuous raster data.

These methods can produce values that
were not present in the original raster.

Cubic convolution may also produce
values outside the original local range.

They are generally unsuitable for
preserving categorical class codes.

## 11. Map algebra

Map algebra performs mathematical,
logical, and statistical operations
on raster data.

It can combine raster layers to
derive new geographic information.

Examples include:
- Calculate elevation differences.
- Identify areas above a threshold.
- Combine environmental suitability factors.
- Calculate vegetation indices.

Input raster alignment, units, resolution,
and NoData behavior must be considered.

## 12. Raster Calculator

Raster Calculator evaluates supported
map algebra expressions.

Example:
Identify locations where elevation
exceeds 1,500 meters.

Raster expressions can combine
arithmetic operations, comparisons,
logical conditions, and supported
raster functions.

A calculation should be checked for
unit compatibility and correct
interpretation of input values.

## 13. Local raster operations

Local operations calculate output
values using corresponding cells
from one or more input rasters.

Example:
Subtract an older elevation raster
from a newer elevation raster.

Each output cell depends on the
input values at its corresponding
geographic position.

Compatible raster grids are important
for meaningful cell-by-cell comparisons.

## 14. Focal raster operations

Focal operations calculate output
values using a neighborhood around
each input cell.

Example:
Calculate mean elevation within
a three-by-three cell neighborhood.

Neighborhood size and shape influence
the resulting spatial patterns.

Focal operations can be used for
smoothing, local variability analysis,
and neighborhood statistics.

## 15. Zonal raster operations

Zonal operations calculate statistics
for groups of cells belonging to
defined zones.

Zones may represent administrative
districts, watersheds, land-cover
classes, or other geographic regions.

Example:
Calculate mean elevation within
each watershed.

A zone can contain geographically
disconnected cells sharing the same
zone identifier.

## 16. Zonal Statistics as Table

Zonal Statistics as Table summarizes
raster values within defined zones
and produces a table.

Example:
Calculate mean annual rainfall for
each administrative district.

The output can contain statistics
such as mean, minimum, maximum,
sum, or standard deviation where
supported.

Zone identifiers should be suitable
for joining results to geographic
features.

Raster resolution and internal zone
representation can affect results,
particularly for small polygons.

## 17. Reclassification

Reclassification replaces original
raster values or value ranges with
new values.

Example:
Convert slope values into suitability
scores from 1 to 5.

Reclassification is useful for
standardizing analytical criteria,
simplifying classifications, and
constructing suitability models.

Class boundaries should be justified
according to the analytical objective.

## 18. Digital elevation models

A digital elevation model, or DEM,
represents elevation as a digital
surface.

Raster DEMs store elevation values
for individual grid cells.

DEMs support terrain analysis,
hydrological modeling, visibility
analysis, and environmental assessment.

The quality of derived terrain
products depends on elevation
accuracy, resolution, and processing
methods.

## 19. DEM, DTM, and DSM

A digital terrain model, or DTM,
typically represents the bare-earth
terrain surface.

A digital surface model, or DSM,
typically includes above-ground
objects such as buildings and
vegetation.

DEM is sometimes used as a general
term for digital elevation products.

Terminology can vary between data
providers.

Always inspect the product metadata
to establish which surface is
represented.

## 20. Slope

Slope describes the steepness of
a terrain surface.

It can be expressed in degrees
or percent rise.

Slope is derived from elevation
differences across neighboring
locations.

Example applications include
construction suitability, erosion
assessment, and terrain accessibility.

Slope values depend on DEM resolution,
elevation accuracy, calculation method,
and horizontal and vertical units.

## 21. Aspect

Aspect describes the direction
toward which a terrain slope faces.

Aspect is commonly represented as
an angular direction.

It is useful for solar exposure,
vegetation analysis, snowmelt studies,
and environmental modeling.

Flat terrain does not have a meaningful
downslope direction.

The treatment of flat cells depends
on the analytical implementation.

## 22. Hillshade

Hillshade simulates terrain illumination
using a specified light direction
and elevation angle.

It helps visualize terrain shape
and surface relief.

Hillshade values depend on the
illumination parameters and terrain
characteristics.

Hillshade is a visualization product
and should not be interpreted as
measured elevation or actual solar
radiation.

## 23. Contours

Contours are lines connecting
locations with equal elevation.

They can be generated from a DEM
using a specified contour interval.

A smaller contour interval produces
more contour lines but does not
increase the accuracy of the DEM.

Contour quality depends on source
elevation quality and raster resolution.

## 24. Viewshed analysis

Viewshed analysis identifies locations
that are potentially visible from
one or more observer positions.

Inputs commonly include an elevation
surface and observer locations.

Observer height, target height,
terrain resolution, and supported
curvature settings can affect results.

A bare-earth elevation model does
not represent visibility obstructions
from buildings or vegetation unless
these are modeled separately.

## 25. Line-of-sight analysis

Line-of-sight analysis evaluates
visibility between an observer
and a target location.

It can identify terrain obstructions
along the connecting path.

Viewshed analysis evaluates visibility
across a geographic area, whereas
line-of-sight analysis evaluates
specific observer-target relationships.

The suitability of the elevation
surface is important for both methods.

## 26. Hydrological analysis

Hydrological terrain analysis uses
elevation information to estimate
surface drainage patterns.

Common products include:
- Flow direction.
- Flow accumulation.
- Drainage networks.
- Watersheds.
- Drainage basins.

Terrain-based hydrological models
simplify real-world water movement.

They do not automatically account
for underground drainage, hydraulic
structures, infiltration, or all
human modifications.

## 27. Fill

The Fill tool can remove depressions
from an elevation surface to support
hydrological analysis.

Some depressions represent elevation
data errors, while others represent
real geographic features.

Filling every depression may remove
meaningful terrain characteristics.

The treatment of depressions should
reflect the hydrological objective
and available reference information.

## 28. Flow direction

Flow direction describes the estimated
direction of surface drainage from
raster cells.

Different flow direction methods
represent drainage differently.

Some methods assign flow to a single
neighboring cell, while others allow
flow to multiple neighboring cells.

The selected method influences
subsequent drainage analysis.

## 29. Flow accumulation

Flow accumulation estimates the
upstream contribution reaching
each raster cell.

Without a weight raster, accumulation
commonly represents the contribution
of upstream cells.

Weighted accumulation can represent
other quantities depending on the
input weights and model assumptions.

High accumulation values often
indicate potential drainage channels.

Flow accumulation is not automatically
equivalent to measured water discharge.

## 30. Watershed delineation

A watershed represents the area
contributing drainage to a specified
outlet location.

Watershed delineation commonly uses
a flow direction raster and outlet
or pour-point locations.

Outlet locations must correspond
to meaningful drainage positions.

Incorrect outlet placement can
produce unexpected watershed boundaries.

## 31. Practical workflow: watershed analysis

Objective: Delineate the drainage
area contributing to a selected
outlet.

Step 1: Prepare an appropriate DEM.

Step 2: Inspect elevation quality
and drainage depressions.

Step 3: Apply suitable hydrological
surface conditioning if required.

Step 4: Calculate flow direction.

Step 5: Calculate flow accumulation.

Step 6: Prepare and verify outlet
locations.

Step 7: Align outlet locations with
appropriate drainage cells where needed.

Step 8: Delineate the watershed.

Step 9: Compare the results with
known drainage features and terrain.

## 32. Spatial interpolation

Spatial interpolation estimates
values at unsampled geographic
locations using available observations.

Example:
Estimate rainfall across a region
using measurements from weather stations.

Interpolation accuracy depends on
sampling density, spatial distribution,
measurement quality, spatial variability,
and model assumptions.

Interpolation does not guarantee
accurate predictions in poorly
sampled areas.

## 33. Inverse Distance Weighted interpolation

Inverse Distance Weighted interpolation,
or IDW, estimates values using
distance-based weighting.

Nearby observations generally receive
greater weight than distant observations.

The power parameter influences how
rapidly the weights decrease with
distance.

IDW is a deterministic interpolation
method.

Its results can be sensitive to
sampling patterns, outliers, search
neighborhoods, and parameter selection.

## 34. Kriging

Kriging is a geostatistical interpolation
approach that models spatial dependence
between observations.

A variogram or related spatial
dependence model influences the
prediction weights.

Kriging can provide prediction
uncertainty estimates under its
model assumptions.

Reliable application requires
appropriate model selection,
data exploration, and validation.

Kriging is not automatically more
accurate than simpler interpolation
methods.

## 35. Spline interpolation

Spline interpolation estimates
a continuous surface using smooth
mathematical functions.

It can be useful for geographic
phenomena expected to vary smoothly.

Spline surfaces may produce values
outside the observed range.

The appropriateness of spline
depends on the phenomenon, sampling
configuration, and interpolation
settings.

## 36. Interpolation validation

Interpolation methods should be
evaluated using observations not
used directly to fit the corresponding
prediction model.

Common evaluation approaches include
holdout validation and cross-validation.

Useful error metrics include:
- Mean error.
- Mean absolute error.
- Root mean square error.

Spatially clustered observations can
make ordinary random validation
overly optimistic.

Spatially separated validation may
better represent performance at
unsampled geographic locations.

## 37. Spatial autocorrelation

Spatial autocorrelation describes
the relationship between geographic
proximity and attribute similarity.

Positive spatial autocorrelation
occurs when nearby locations tend
to have similar values.

Negative spatial autocorrelation
occurs when nearby locations tend
to have dissimilar values.

The measured relationship depends
on how spatial neighbors and
weights are defined.

## 38. Global Moran's I

Global Moran's I measures overall
spatial autocorrelation for a
specified attribute and spatial
weights structure.

Positive values generally indicate
clustering of similar values.

Negative values generally indicate
spatial dispersion of similar values.

Statistical significance should be
evaluated using the applicable
reference distribution or test.

The statistic should not be interpreted
without considering spatial weights,
sample size, and data characteristics.

## 39. Hot spot analysis

Hot spot analysis identifies spatial
clusters of relatively high or low
attribute values.

The Getis-Ord Gi* statistic is one
method used for this purpose.

A statistically significant hot spot
is not simply a feature with a high
attribute value.

It represents a location associated
with a concentration of high values
under the specified spatial model.

Spatial scale and neighborhood
definition influence the results.

## 40. Kernel density

Kernel density estimation creates
a continuous density surface from
input geographic features.

It is commonly used to explore
the spatial concentration of events,
facilities, or other phenomena.

Search radius influences the degree
of smoothing.

A small radius emphasizes local
patterns, while a larger radius
produces broader patterns.

Density does not automatically
represent probability, risk, or
causal relationships.

## 41. Euclidean distance

Euclidean distance represents
straight-line separation in a
planar coordinate framework.

Distance-based raster analysis can
calculate proximity to source
locations across a geographic area.

Straight-line distance does not
account for roads, barriers,
terrain difficulty, or travel costs.

The coordinate system and measurement
method influence the interpretation
of calculated distances.

## 42. Cost distance

Cost distance represents accumulated
movement cost across a geographic
surface.

Movement cost may depend on slope,
land cover, travel difficulty,
or other modeled factors.

A cost raster represents the
relative or absolute cost of
movement through locations.

The least-cost route is not
necessarily the shortest route
in geographic distance.

Cost units and model assumptions
must be clearly documented.

## 43. Distance Accumulation

Distance Accumulation can calculate
accumulated distance or cost from
source locations using supported
distance and movement factors.

It can account for factors such
as barriers, terrain surfaces,
cost surfaces, and directional
movement effects.

The resulting values depend on
the selected inputs and parameters.

For simple proximity analysis,
a more complex cost model may
not be necessary.

## 44. Network analysis

Network analysis evaluates movement
and accessibility through connected
transportation or other modeled
networks.

Examples include:
- Shortest routes.
- Closest facilities.
- Service areas.
- Origin-destination cost matrices.

Network analysis can account for
travel restrictions, directionality,
and network impedance.

Network-based travel distance differs
from straight-line proximity.

## 45. Service area analysis

A service area represents locations
reachable through a network within
a specified travel cost.

Travel cost may be measured using
time, distance, or another supported
impedance.

Example:
Identify areas accessible within
15 minutes of a hospital.

Results depend on network connectivity,
travel speeds, restrictions, and
travel mode assumptions.

A circular buffer is not equivalent
to a network-based service area.

## 46. Suitability analysis

Suitability analysis evaluates how
appropriate geographic locations
are for a specified purpose.

Examples include:
- Solar energy development.
- Agricultural land assessment.
- Facility location.
- Conservation planning.

Suitability models commonly combine
multiple geographic criteria.

Criteria selection, standardization,
weights, and constraints should
reflect the decision objective.

## 47. Weighted suitability models

A weighted suitability model combines
standardized criteria using assigned
relative weights.

A simple weighted sum can be
represented as:

Suitability = sum(weight_i * score_i)

Weights are commonly normalized
to sum to one or 100 percent.

Criteria should use compatible
scoring scales and consistent
preference directions.

A high score should have a consistent
meaning across the model.

Weights represent decision assumptions,
not automatically established
scientific facts.

## 48. Weighted Overlay and Weighted Sum

Weighted Overlay combines standardized
raster criteria using relative
influence weights and a common
evaluation scale.

Weighted Sum combines numeric
raster values using assigned
multipliers.

Weighted Sum does not inherently
require the same integer evaluation
scale as Weighted Overlay.

Input standardization is important
when criteria have different units
or numerical ranges.

Tool requirements and supported
input types should be verified
for the installed software version.

## 49. Constraints and suitability factors

A suitability factor represents
a criterion contributing to the
relative preference of locations.

A constraint excludes locations
that are not acceptable.

Example:
Distance to roads may be a
suitability factor for a facility.

Protected land may be an exclusion
constraint.

A low suitability score is not
necessarily equivalent to an
absolute exclusion.

## 50. Sensitivity analysis

Sensitivity analysis evaluates how
results change when model assumptions
or parameters are modified.

For suitability analysis, sensitivity
testing can compare alternative
criterion weights and classification
thresholds.

Locations that remain suitable across
multiple plausible scenarios may
be more robust than locations
selected under only one scenario.

Sensitivity analysis does not
eliminate uncertainty, but it helps
identify influential assumptions.

## 51. Practical workflow: solar farm suitability

Objective: Identify potential areas
for solar energy development.

Prepare relevant elevation, land
cover, infrastructure, and exclusion
datasets.

Derive terrain slope.

Calculate proximity to relevant
infrastructure.

Standardize suitable criteria into
a common preference scale.

Exclude prohibited or unsuitable
areas using defined constraints.

Assign justified criterion weights.

Combine the criteria into a
suitability surface.

Evaluate alternative weighting
scenarios.

Review candidate locations against
additional engineering, environmental,
and regulatory information.

The model is a screening tool,
not a final development approval.

## 52. Change detection

Change detection identifies differences
between geographic datasets representing
different times.

Examples include land-cover change,
urban expansion, and elevation change.

Reliable comparison requires compatible
spatial references, classification
definitions, resolution, alignment,
and observation conditions.

Differences between datasets may
result from data quality or processing
methods rather than actual geographic
change.

## 53. Land-cover change matrix

A land-cover change matrix summarizes
transitions between land-cover classes
at different observation times.

Example:
Calculate the area converted from
agricultural land to urban land.

Raster classifications should use
compatible class definitions and
aligned grids.

The area associated with each
transition must be calculated using
appropriate spatial measurement methods.

Classification errors can propagate
into estimated change statistics.

## 54. Normalized Difference Vegetation Index

The Normalized Difference Vegetation
Index, or NDVI, uses red and
near-infrared spectral information.

NDVI = (NIR - Red) / (NIR + Red)

For suitable nonnegative reflectance
values and a nonzero denominator,
NDVI ranges from minus one to one.

Higher positive values often indicate
greater photosynthetically active
vegetation.

NDVI is influenced by vegetation
type, soil background, atmospheric
conditions, sensor characteristics,
and observation timing.

NDVI is not a direct universal
measurement of vegetation health.

## 55. Extract by Mask

Extract by Mask creates a raster
output restricted to locations
defined by a mask.

The mask can represent a geographic
study area using supported raster
or feature inputs.

Example:
Extract elevation values within
a watershed boundary.

Raster alignment, cell size, and
mask representation can influence
the output.

Cells outside the applicable mask
are generally represented as NoData.

## 56. Raster conversion

Raster To Polygon converts suitable
categorical raster regions into
polygon features.

Polygon To Raster represents polygon
features as raster cells.

Conversion can change how geographic
boundaries are represented.

Cell size, assignment method, and
grid alignment affect rasterized
outputs.

Repeated conversion between vector
and raster formats can introduce
additional spatial generalization.

## 57. Raster functions versus geoprocessing

Raster functions can apply supported
image and raster operations dynamically
within a processing chain.

Geoprocessing tools commonly produce
persistent analytical output datasets.

The appropriate approach depends
on the need for interactive
visualization, permanent results,
processing performance, and
reproducibility.

Dynamic processing results may
require explicit export or persistence
for subsequent workflows.

## 58. Spatial analysis licensing

Some ArcGIS Pro spatial analysis
capabilities require additional
licenses or extensions.

Examples include capabilities associated
with Spatial Analyst, Geostatistical
Analyst, 3D Analyst, and Network Analyst.

Availability depends on the specific
tool, software version, licensing
model, and organizational configuration.

Verify the requirements of the
intended tool before designing
a production workflow.

## 59. Common spatial analysis errors

Incorrect distance or area:
Check coordinate systems, units,
and measurement methods.

Unexpected raster values:
Check NoData handling, resampling,
data types, and calculation expressions.

Misaligned raster outputs:
Check cell size, grid origin,
coordinate system, and Snap Raster.

Unrealistic interpolation:
Check observation distribution,
outliers, parameters, and validation.

Unexpected watershed boundaries:
Check elevation quality, flow
direction, and outlet placement.

Unreliable suitability results:
Check criteria selection, scoring,
weights, and exclusion constraints.

## 60. Spatial analysis reproducibility

Document input datasets and their
sources.

Record coordinate systems and
measurement units.

Record software versions, tools,
parameters, and environment settings.

Preserve important intermediate
datasets when required.

Document assumptions and model
limitations.

Evaluate outputs using independent
reference information where available.

A visually convincing map does
not establish analytical validity.

## 61. Scope and limitations

These notes provide general educational
guidance for spatial analysis in
ArcGIS Pro.

They are original AI-assisted explanations
and are not official Esri documentation.

Tool behavior, supported parameters,
licensing requirements, and available
analytical methods may vary by
software version and configuration.

The examples are illustrative and
do not represent validated scientific
or engineering models.

The content requires independent
technical review before use in
production workflows.
