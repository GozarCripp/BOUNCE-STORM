using System.Collections.Generic;
using UnityEngine;

namespace BounceStorm.Art
{
    /// <summary>
    /// Light spring-bone physics for the ponytail and the toned-down chest bounce.
    /// Each root bone and its first-child chain lag behind the body and spring back to their rest pose.
    /// Runs after the Animator (LateUpdate), at a fixed 60 Hz substep so it behaves the same at any frame
    /// rate, on scaled time so it slows down with the slow-mo. The drawn pose is blended between the last two
    /// steps, so slow-mo stays smooth (at 0.2x there are only 12 steps a second). maxAngle caps the swing.
    /// </summary>
    [DefaultExecutionOrder(10000)]
    public class SpringBones : MonoBehaviour
    {
        [System.Serializable]
        public struct SphereCollider
        {
            public Transform bone;
            public Vector3 offset;   // in the bone's local space
            public float radius;
        }

        [Tooltip("Root bones; each chain follows the first child down to the leaf.")]
        public Transform[] roots;
        [Tooltip("How hard a bone pulls back to its rest pose (per second).")]
        [Range(0f, 40f)] public float stiffness = 8f;
        [Tooltip("Fraction of the swing lost each 60 Hz step: higher settles faster.")]
        [Range(0f, 1f)] public float drag = 0.2f;
        [Tooltip("World-space pull, metres per second, scaled by bone length.")]
        public Vector3 gravity = new Vector3(0f, -0.5f, 0f);
        [Tooltip("Largest swing away from the rest pose, degrees.")]
        [Range(0f, 90f)] public float maxAngle = 30f;
        [Tooltip("Length of the leaf bone's tail, along its local Y, in metres.")]
        public float leafLength = 0.1f;
        [Tooltip("Spheres the chain can't pass through (head, chest).")]
        public SphereCollider[] colliders = new SphereCollider[0];

        const float Step = 1f / 60f;

        class Joint
        {
            public Transform bone;
            public Quaternion restLocal;
            public Vector3 axis;      // local direction of the tail
            public float length;
            public Vector3 tail, prevTail;
            public Quaternion pose, prevPose;   // local rotation after the last two steps
        }

        readonly List<Joint> joints = new List<Joint>();
        float accumulator;

        void OnEnable() => Build();

        void OnDisable()
        {
            foreach (var j in joints) j.bone.localRotation = j.restLocal;
            joints.Clear();
        }

        void Build()
        {
            joints.Clear();
            accumulator = 0f;
            if (roots == null) return;
            foreach (var root in roots)
            {
                for (var b = root; b != null; b = b.childCount > 0 ? b.GetChild(0) : null)
                {
                    var local = b.childCount > 0 ? b.GetChild(0).localPosition : Vector3.up * leafLength / Mathf.Max(1e-6f, b.lossyScale.y);
                    var tail = b.TransformPoint(local);
                    joints.Add(new Joint
                    {
                        bone = b, restLocal = b.localRotation, axis = local.normalized,
                        length = Vector3.Distance(b.position, tail), tail = tail, prevTail = tail,
                        pose = b.localRotation, prevPose = b.localRotation,
                    });
                }
            }
        }

        /// <summary>Snap every bone back to rest and stop all motion (e.g. after a teleport).</summary>
        public void ResetPose()
        {
            foreach (var j in joints) j.bone.localRotation = j.restLocal;
            Build();
        }

        void LateUpdate() => Advance(Time.deltaTime);

        /// <summary>Advance by dt seconds in fixed 60 Hz steps, then draw the pose between the last two.</summary>
        public void Advance(float dt)
        {
            accumulator = Mathf.Min(accumulator + dt, Step * 4f);   // don't spiral after a hitch
            while (accumulator >= Step)
            {
                accumulator -= Step;
                Simulate(Step);
            }
            float blend = accumulator / Step;
            foreach (var j in joints) j.bone.localRotation = Quaternion.Slerp(j.prevPose, j.pose, blend);
        }

        void Simulate(float dt)
        {
            float keep = 1f - drag;
            foreach (var j in joints)   // parents come first, so children see their parent's new pose
            {
                var restRot = j.bone.parent.rotation * j.restLocal;
                var pos = j.bone.position;
                var restDir = restRot * j.axis;

                var next = j.tail
                           + (j.tail - j.prevTail) * keep
                           + restDir * (stiffness * j.length * dt)
                           + gravity * (j.length * dt);
                var dir = (next - pos).normalized;

                // cap the swing, then push out of the collision spheres
                float angle = Vector3.Angle(restDir, dir);
                if (angle > maxAngle) dir = Vector3.Slerp(restDir, dir, maxAngle / angle);
                next = pos + dir * j.length;
                foreach (var c in colliders)
                {
                    if (c.bone == null) continue;
                    var centre = c.bone.TransformPoint(c.offset);
                    var away = next - centre;
                    if (away.sqrMagnitude < c.radius * c.radius)
                        next = pos + (centre + away.normalized * c.radius - pos).normalized * j.length;
                }

                j.prevTail = j.tail;
                j.tail = next;
                j.bone.rotation = Quaternion.FromToRotation(restDir, next - pos) * restRot;
                j.prevPose = j.pose;
                j.pose = j.bone.localRotation;
            }
        }
    }
}
