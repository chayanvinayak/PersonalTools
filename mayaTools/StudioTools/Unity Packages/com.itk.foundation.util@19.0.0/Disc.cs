using System.Collections.Generic;
using UnityEngine;
using System.Linq;
using System;

namespace ITK
{
    public struct Disc
    {
        public Plane Plane => new Plane(Normal, Position);

        public Vector3 Position;
        public Vector3 Normal;
        public float Radius; // a loose 'bounds' for the surface within this plane

        public Disc(Vector3 position, Vector3 normal, float radius)
        {
            Position = position;
            Normal = normal;
            Radius = radius;
        }

        public Disc(Plane plane, List<Vector3> pointsOnPlane)
        {
            Normal = plane.normal;
            Position = Vector3.zero;
            Radius = 0;
            foreach (var point in pointsOnPlane)
            {
                Position += point;
            }
            Position *= 1f / pointsOnPlane.Count; // average position

            foreach (var point in pointsOnPlane)
            {
                Radius = Mathf.Max(Radius, Vector3.SqrMagnitude(point - Position));
            }
            Radius = Mathf.Sqrt(Radius);
        }

        public Disc InverseTransform(Transform localSpace)
        {
            var scale = Mathf.Max(localSpace.lossyScale.x, Mathf.Max(localSpace.lossyScale.y, localSpace.lossyScale.z)); // use largest axis to scale radius
            return new Disc(localSpace.InverseTransformPoint(Position), localSpace.InverseTransformDirection(Normal), Radius * scale);
        }

        public void ConservativeClip(ref Bounds localBounds)
        {
            // returns a conservative localBounds after clipping
            // remember that the positive side of the plane is clipped
            // there is probably a really nice way to do this, but this works ok for now and doesn't hurt my brain.
            var plane = Plane;
            var min = localBounds.min;
            var max = localBounds.max;
            var clipBitField =
                (plane.GetSide(new Vector3(min.x, min.y, min.z)) ? 0b0000_0001 : 0) |
                (plane.GetSide(new Vector3(min.x, min.y, max.z)) ? 0b0000_0010 : 0) |
                (plane.GetSide(new Vector3(min.x, max.y, min.z)) ? 0b0000_0100 : 0) |
                (plane.GetSide(new Vector3(min.x, max.y, max.z)) ? 0b0000_1000 : 0) |
                (plane.GetSide(new Vector3(max.x, min.y, min.z)) ? 0b0001_0000 : 0) |
                (plane.GetSide(new Vector3(max.x, min.y, max.z)) ? 0b0010_0000 : 0) |
                (plane.GetSide(new Vector3(max.x, max.y, min.z)) ? 0b0100_0000 : 0) |
                (plane.GetSide(new Vector3(max.x, max.y, max.z)) ? 0b1000_0000 : 0);

            // not clipped?
            if (clipBitField == 0) return;
            // fully clipped?
            if (clipBitField == 0b1111_1111) { localBounds.size = Vector3.zero; return; } 
            // left clipped?
            if ((clipBitField & 0b0000_1111) == 0b0000_1111)
            {
                var conservativeDistanceToLeft = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, min.y, min.z)),
                                                                     plane.GetDistanceToPoint(new Vector3(min.x, min.y, max.z))),
                                                           Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, max.y, min.z)),
                                                                     plane.GetDistanceToPoint(new Vector3(min.x, max.y, max.z))));
                localBounds.min = localBounds.min.WithX(min.x + conservativeDistanceToLeft);
            }
            // right clipped?
            else if ((clipBitField & 0b1111_0000) == 0b1111_0000)
            {
                var conservativeDistanceToRight = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, min.y, min.z)),
                                                                      plane.GetDistanceToPoint(new Vector3(max.x, min.y, max.z))),
                                                            Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, max.y, min.z)),
                                                                      plane.GetDistanceToPoint(new Vector3(max.x, max.y, max.z))));
                localBounds.max = localBounds.max.WithX(max.x - conservativeDistanceToRight);
            }            
            // bottom clipped?
            if ((clipBitField & 0b0011_0011) == 0b0011_0011)
            {
                var conservativeDistanceToBottom = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, min.y, min.z)),
                                                                       plane.GetDistanceToPoint(new Vector3(min.x, min.y, max.z))),
                                                             Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, min.y, min.z)),
                                                                       plane.GetDistanceToPoint(new Vector3(max.x, min.y, max.z))));
                localBounds.min = localBounds.min.WithY(min.y + conservativeDistanceToBottom);
            }
            // top clipped?
            else if ((clipBitField & 0b1100_1100) == 0b1100_1100)
            {
                var conservativeDistanceToTop = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, max.y, min.z)),
                                                                    plane.GetDistanceToPoint(new Vector3(min.x, max.y, max.z))),
                                                          Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, max.y, min.z)),
                                                                    plane.GetDistanceToPoint(new Vector3(max.x, max.y, max.z))));
                localBounds.max = localBounds.max.WithY(max.y - conservativeDistanceToTop);
            }

            // front clipped?
            if ((clipBitField & 0b0101_0101) == 0b0101_0101)
            {
                var conservativeDistanceToFront = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, min.y, min.z)),
                                                                      plane.GetDistanceToPoint(new Vector3(min.x, max.y, min.z))),
                                                            Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, min.y, min.z)),
                                                                      plane.GetDistanceToPoint(new Vector3(max.x, max.y, min.z))));
                localBounds.min = localBounds.min.WithZ(min.z + conservativeDistanceToFront);
            }
            // back clipped?
            else if ((clipBitField & 0b1010_1010) == 0b1010_1010)
            {
                var conservativeDistanceToBack = Mathf.Min(Mathf.Min(plane.GetDistanceToPoint(new Vector3(min.x, min.y, max.z)),
                                                                     plane.GetDistanceToPoint(new Vector3(min.x, max.y, max.z))),
                                                           Mathf.Min(plane.GetDistanceToPoint(new Vector3(max.x, min.y, max.z)),
                                                                     plane.GetDistanceToPoint(new Vector3(max.x, min.y, max.z))));
                localBounds.max = localBounds.max.WithZ(max.z - conservativeDistanceToBack);
            }
        }
    }
}
