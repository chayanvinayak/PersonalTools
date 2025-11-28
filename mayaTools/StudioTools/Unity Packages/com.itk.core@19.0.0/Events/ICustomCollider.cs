using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITK {

    /// <summary>
    /// The CustomCollider interface allows you to write your own analytic colliders that participate in the ITK
    /// input routing process.  This is useful to create procedural colliders that would be painful or impossible
    /// to create using Unity's built-in colliders.  For example, when building curved interfaces, it is useful to
    /// create curved colliders that represent curved surfaces that you can interact with, and you could use the
    /// ICustomCollider interface to do so.
    ///
    /// To use the ICustomCollider interface, you would create a MonoBehaviour that implements the interface, and
    /// attach the new component as a sibling of a collider or colliders you would like to modify.  It is important
    /// that the colliders attached to the same gameObject act as a superset of the custom collider.  A recommended
    /// workflow is to create a BoxCollider that acts as a bounding box to your custom collider.
    ///
    /// The methods to implement on this interface all assume that the collider and the arguments are in world-space.
    /// </summary>
    public interface ICustomCollider {

        /// <summary>
        /// Perform a raycast in world-space against this custom collider.  This method returns true if the ray hits
        /// the collider, false otherwise.  For rays that start inside of the collider, they must first exist the collider
        /// before registering a hit.  As a consequence, rays that start inside of convex custom colliders must never
        /// register a hit.
        /// </summary>
        bool Raycast(Ray ray, out RaycastHit hit, int layerMask);

        /// <summary>
        /// Returns whether or not a sphere places at a world-space position with a given radius would intersect the custom
        /// collider.
        /// </summary>
        bool OverlapSphere(Vector3 worldPoint, float radius, int layerMask);

        /// <summary>
        /// Given a world-space point, return the world-space point on the custom collider that is closest.
        /// </summary>
        Vector3 ClosestPoint(Vector3 worldPoint);

    }

    public interface ISurfaceCollider
    {
        // convers a worldspace point into a 2d point on the surface
        // the coordinates are in meters & the orgin is in the center of the surface
        Vector2 GetSurfacePoint(Vector3 worldPoint);
    }
}
