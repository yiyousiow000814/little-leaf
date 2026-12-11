"""Canonical geometry requirement identifiers and owners."""

NAMES = (
    "Coordinate System", "Unit & Scale", "Projection", "Transformation", "Pivot & Origin",
    "Dimensions", "Internal Proportion", "Topology", "Thickness", "Symmetry & Alignment",
    "Relative Scale", "Attachment", "Support", "Fit & Clearance", "Modular Connection",
    "Footprint", "Volume", "Intersection", "Containment", "Accessibility",
    "Skeleton", "Body Proportion", "Joint Limits", "Limb Consistency", "Body Envelope",
    "Reachability", "Contact Constraints", "Motion Continuity", "Swept Volume", "Grounding & Balance",
    "Depth Ordering", "Partial Occlusion", "Self-Occlusion", "Clipping", "Visibility Continuity",
    "Camera Consistency", "Visual Registration", "Picking Geometry", "Shadow & Light Geometry",
    "Rendering Equivalence",
)
RULES = {f"GEO{index:02d}": name for index, name in enumerate(NAMES, 1)}
