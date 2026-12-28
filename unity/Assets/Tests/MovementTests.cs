using System;
using NUnit.Framework;
using UnityEngine;
using Object = UnityEngine.Object;

namespace PumpDump.Tests
{
    /// Runs the real Movement.Step tick by tick in small hand-built worlds, with its own tuning so
    /// changing the game's numbers doesn't break these. Forward is +Z.
    public class MovementTests
    {
        const float DT = 1 / 60f, Radius = 16;
        MovementTuning t;
        GameObject world;

        static readonly MoveInput None = new();
        static readonly MoveInput Forward = new() { wish = Vector2.up };
        static readonly MoveInput Sprint = new() { wish = Vector2.up, sprint = true };
        static readonly MoveInput Slide = new() { wish = Vector2.up, sprint = true, slide = true };
        static readonly MoveInput DashIn = new() { wish = Vector2.up, dash = true };

        [SetUp]
        public void SetUp()
        {
            t = ScriptableObject.CreateInstance<MovementTuning>();
            t.eyeHeight = 64;
            t.walkSpeed = 200; t.sprintSpeed = 300;
            t.groundAccel = 2000; t.groundFriction = 2000; t.overspeedDecel = 300;
            t.airAccel = 400; t.maxSpeed = 1000;
            t.slideStartSpeed = 250; t.slideMinSpeed = 100; t.slideBoost = 100; t.slideBoostCooldown = 0.5f;
            t.slideFriction = 100; t.slideSteer = 300; t.slideSpeed = 0;
            t.dashCharges = 3; t.dashRecharge = 1; t.dashSpeed = 900; t.dashTime = 0.2f; t.dashExitSpeed = 500; t.dashJumpSpeed = 800;
            t.slamSpeed = 2000; t.slamBounceTime = 0.2f; t.slamBounceRatio = 0.5f; t.slamBounceMaxHeight = 400;
            t.grappleRange = 3000; t.grappleHookSpeed = 6000; t.grapplePullSpeed = 1200; t.grapplePullAccel = 6000; t.grappleReleaseDistance = 100;
            t.gravity = 800; t.jumpHeight = 50; t.coyoteTime = 0.1f; t.jumpBufferTime = 0.1f;
            t.airJumps = 1; t.airJumpHeight = 40; t.airJumpRedirect = 1;
            t.wallRunSpeed = 450; t.wallRunAccel = 600; t.wallRunMinSpeed = 150; t.wallRunGravity = 150; t.wallRunRiseSpeed = 100;
            t.wallRunFallSpeed = 100000; t.wallRunMaxTime = 1.5f; t.wallHangMaxTime = 2; t.wallMinHeight = 24;
            t.wallJumpPush = 300; t.wallJumps = 3;
            world = new GameObject("Test world");
            Block(new(-5000, -20, -5000), new(5000, 0, 5000));
        }

        [TearDown]
        public void TearDown()
        {
            Object.DestroyImmediate(world);
            Object.DestroyImmediate(t);
        }

        void Block(Vector3 min, Vector3 max)
        {
            var go = new GameObject { layer = World.Layer };
            go.transform.SetParent(world.transform);
            go.transform.position = (min + max) / 2;
            go.AddComponent<BoxCollider>().size = max - min;
            Physics.SyncTransforms();
        }

        /// A wedge rising towards +Z.
        void Ramp(float zStart, float run, float degrees)
        {
            var rise = run * Mathf.Tan(degrees * Mathf.Deg2Rad);
            var z = zStart + run;
            var mesh = new Mesh
            {
                vertices = new Vector3[] { new(-300, 0, zStart), new(300, 0, zStart), new(-300, 0, z), new(300, 0, z), new(-300, rise, z), new(300, rise, z) },
                triangles = new[] { 0, 4, 5, 0, 5, 1, 2, 3, 5, 2, 5, 4, 0, 1, 3, 0, 3, 2, 0, 2, 4, 1, 5, 3 },
            };
            var go = new GameObject { layer = World.Layer };
            go.transform.SetParent(world.transform);
            var c = go.AddComponent<MeshCollider>();
            c.convex = true;
            c.sharedMesh = mesh;
            Physics.SyncTransforms();
        }

        MovementState Step(MovementState s, MoveInput input, float dt = DT) => Movement.Step(s, input, t, dt);

        MovementState Run(MovementState s, MoveInput input, float seconds, Action<MovementState> each = null)
        {
            for (var i = 0; i < Mathf.RoundToInt(seconds / DT); i++)
            {
                s = Step(s, input);
                each?.Invoke(s);
            }
            return s;
        }

        MovementState Settle(Vector3 at)
        {
            var s = Run(MovementState.At(at), None, 0.5f);
            Assert.IsTrue(s.onGround, "didn't land");
            return s;
        }

        static float Speed(MovementState s) => Movement.Flat(s.velocity).magnitude;
        static void Near(float actual, float expected, float within, string what = "") => Assert.AreEqual(expected, actual, within, what);

        [Test]
        public void WalkAndSprintReachTheirTopSpeeds()
        {
            var start = Settle(Vector3.zero);
            Near(Speed(Run(start, Forward, 1)), 200, 0.01f);
            Near(Speed(Run(start, Sprint, 1)), 300, 0.01f);
            Near(Speed(Run(start, new MoveInput { wish = Vector2.down, sprint = true }, 1)), 200, 0.01f, "sprint only counts forwards");
        }

        [Test]
        public void FrictionStopsYou() => Assert.AreEqual(Vector3.zero, Run(Run(Settle(Vector3.zero), Forward, 1), None, 0.5f).velocity);

        [Test]
        public void YawTurnsTheWishDirection()
        {
            var s = Run(Settle(Vector3.zero), new MoveInput { wish = Vector2.up, yaw = Mathf.PI / 2 }, 1);
            Assert.Greater(s.position.x, 100);
            Near(s.position.z, 0, 0.01f);
        }

        [TestCase(30)]
        [TestCase(60)]
        [TestCase(144)]
        public void JumpApexMatchesTheTuningAtAnyTickRate(int hz)
        {
            var dt = 1f / hz;
            var s = Settle(Vector3.zero);
            var ground = s.position.y;
            s = Step(s, new MoveInput { jump = true }, dt);
            var apex = s.position.y;
            for (var i = 0; i < 2 * hz; i++)
            {
                s = Step(s, None, dt);
                apex = Mathf.Max(apex, s.position.y);
            }
            Assert.IsTrue(s.onGround);
            Near(apex - ground, 50, 0.2f);
        }

        [Test]
        public void FallsUnderGravity()
        {
            var s = Run(MovementState.At(new(0, 500, 0)), None, 0.5f);
            Near(s.position.y, 400, 0.05f);
            Near(s.velocity.y, -400, 0.05f);
        }

        [Test]
        public void CannotJumpInTheAirWithoutAnAirJumpLeft() =>
            Assert.Less(Step(MovementState.At(new(0, 500, 0)), new MoveInput { jump = true }).velocity.y, 0);

        [Test]
        public void WallsStopYouAndCannotBeTunnelledThrough()
        {
            Block(new(-500, 0, 199), new(500, 300, 201));
            const float limit = 199 - Radius;
            var s = Run(Settle(Vector3.zero), Sprint, 3, x => Assert.LessOrEqual(x.position.z, limit + 0.01f));
            Assert.Greater(s.position.z, limit - 1);

            var fast = MovementState.At(new(0, 50, 0));
            fast.velocity = new(0, 0, 50000);
            fast = Step(fast, None);
            Assert.LessOrEqual(fast.position.z, limit + 0.01f);
            Near(fast.velocity.z, 0, 0.5f);

            var diagonal = new MoveInput { wish = new Vector2(1, 1).normalized };
            Assert.Greater(Run(Settle(Vector3.zero), diagonal, 3).position.x, 250, "should slide along the wall");
        }

        [Test]
        public void CornersStopYouWithoutJitter()
        {
            Block(new(-500, 0, 199), new(500, 300, 201));
            Block(new(99, 0, -500), new(101, 300, 500));
            var into = new MoveInput { wish = new Vector2(1, 1).normalized };
            var wedged = Run(Settle(Vector3.zero), into, 3);
            Run(wedged, into, 1, s => Assert.Less(Vector3.Distance(s.position, wedged.position), 0.05f));
        }

        [Test]
        public void WalksUpAGentleRamp()
        {
            Ramp(100, 400, 30);
            var s = Run(Settle(Vector3.zero), Forward, 2);
            Assert.IsTrue(s.onGround);
            Assert.Greater(s.position.y, 100);
        }

        [Test]
        public void CannotWalkUpASteepRampAndSlidesDownIt()
        {
            Ramp(100, 200, 60);
            Run(Settle(Vector3.zero), Sprint, 3, s => Assert.Less(s.position.y, 20));
            var down = Run(MovementState.At(new(0, 250, 200)), None, 3);
            Assert.IsTrue(down.onGround && down.position.y < 1 && down.position.z < 100, $"{down.position}");
        }

        [TestCase(12, true)]
        [TestCase(17.5f, true)]
        [TestCase(24, false)]
        public void StepsUpToTheStepHeight(float height, bool climbs)
        {
            Block(new(-500, 0, 100), new(500, height, 600));
            var s = Run(Settle(Vector3.zero), Forward, 2);
            Near(s.position.y, climbs ? height : 0, 0.5f);
            if (!climbs) Assert.LessOrEqual(s.position.z, 100 - Radius + 0.5f);
        }

        [Test]
        public void WalksDownStairsWithoutFalling()
        {
            for (var k = 0; k < 4; k++) Block(new(-500, 0, -300), new(500, 12 * (4 - k), 32 * k));
            var airborne = 0;
            var s = Run(Settle(new(0, 48, -100)), Forward, 2, x =>
            {
                airborne = x.onGround ? 0 : airborne + 1;
                Assert.LessOrEqual(airborne, 2);
            });
            Assert.IsTrue(s.onGround && s.position.y < 0.5f);
        }

        [Test]
        public void CoyoteTimeAllowsAJumpJustAfterALedge()
        {
            Block(new(-500, 0, -300), new(500, 200, 100));
            var jump = new MoveInput { wish = Vector2.up, jump = true };
            var s = Settle(new(0, 200, 0));
            while (s.onGround) s = Step(s, Forward);
            var late = Step(Run(s, Forward, 3 * DT), jump);
            Assert.IsTrue(late.velocity.y > 0 && late.airJumps == 1, "a ground jump, not the double jump");
            Assert.AreEqual(0, Step(Run(s, Forward, 12 * DT), jump).airJumps, "too late: spends the double jump");
            Assert.IsTrue(Run(s, Forward, 3).onGround);
        }

        [TestCase(10, true)]
        [TestCase(80, false)]
        public void AJumpPressedJustBeforeLandingStillJumps(float pressAt, bool jumps)
        {
            var s = MovementState.At(new(0, 100, 0));
            bool pressed = false, landed = false, rose = false;
            for (var i = 0; i < 60; i++)
            {
                var press = !pressed && s.position.y < pressAt;
                pressed |= press;
                s = Step(s, new MoveInput { jump = press });
                landed |= s.onGround;
                rose |= landed && s.velocity.y > 0;
            }
            Assert.AreEqual(jumps, rose);
        }

        [Test]
        public void LandingKeepsMostOfYourSpeed()
        {
            var s = MovementState.At(new(0, 30, 0));
            s.velocity = new(0, 0, 500);
            while (!s.onGround) s = Step(s, Sprint);
            s = Run(s, Sprint, 0.1f);
            Assert.Greater(Speed(s), 450);
            Near(Speed(Run(s, Sprint, 2)), 300, 0.01f);
        }

        // ---- walls: a tall one on the right, its face at x = 100, running along Z ----

        void SideWall() => Block(new(100, 0, -1000), new(120, 1000, 5000));

        static MovementState BesideWall(float height)
        {
            var s = MovementState.At(new(100 - Radius - 2, height, 0));
            s.velocity = new(0, 0, 300);
            s.wallJumps = 3;
            return s;
        }

        [Test]
        public void RunningAlongAWallInTheAirWallRuns()
        {
            SideWall();
            var s = Run(BesideWall(300), Sprint, 1, x => Assert.AreEqual(WallKind.Run, x.wall?.kind));
            Near(300 - s.position.y, 73, 2, "free fall would drop 400");
            Near(Speed(s), 450, 0.05f);
        }

        [Test]
        public void WallRunsEndAndTheSameWallCannotBeGrabbedAgain()
        {
            SideWall();
            int ticks = 0, ended = 0;
            var s = Run(BesideWall(600), Sprint, 4, x =>
            {
                ticks++;
                if (ended == 0 && x.wall == null) ended = ticks;
                else if (ended != 0) Assert.IsNull(x.wall);
            });
            Near(ended * DT, 1.5f, 3 * DT);
            Assert.IsTrue(s.onGround && s.lastWall == null, "landing frees the wall");
        }

        [Test]
        public void NoWallRunTooLowOrTooSlow()
        {
            SideWall();
            Assert.IsNull(Step(BesideWall(10), Sprint).wall);
            var slow = BesideWall(300);
            slow.velocity.z = 100;
            Assert.IsNull(Step(slow, Sprint).wall);
        }

        [Test]
        public void WallJumpPushesOffAndUp()
        {
            SideWall();
            var s = Step(Run(BesideWall(300), Sprint, 0.5f), new MoveInput { wish = Vector2.up, sprint = true, jump = true, yaw = -30 * Mathf.Deg2Rad });
            Assert.IsNull(s.wall);
            Assert.AreEqual(2, s.wallJumps);
            Assert.IsTrue(s.velocity.x < -250 && s.velocity.y > 200 && s.velocity.z > 400, $"{s.velocity}");
        }

        [Test]
        public void WallHangHoldsStillUntilTimedOut()
        {
            SideWall();
            var hang = new MoveInput { hang = true };
            var s = BesideWall(300);
            s.velocity = new(0, -200, 0);
            s = Step(s, hang);
            Assert.AreEqual(WallKind.Hang, s.wall?.kind);
            var y = s.position.y;
            var held = Run(s, hang, 1.5f, x => Assert.IsTrue(x.velocity == Vector3.zero && Mathf.Abs(x.position.y - y) < 0.01f));
            var released = Run(held, None, 0.2f);
            Assert.IsTrue(released.wall == null && released.velocity.y < 0);
            Assert.IsNull(Run(s, hang, 2.2f).wall);
        }

        [Test]
        public void WallJumpAcrossACorridorRunsOnTheFarWall()
        {
            SideWall();
            Block(new(-220, 0, -1000), new(-200, 1000, 5000));
            var towards = new MoveInput { wish = Vector2.up, sprint = true, yaw = -30 * Mathf.Deg2Rad };
            var jump = towards;
            jump.jump = true;
            var s = Step(Run(BesideWall(300), Sprint, 0.3f), jump);
            for (var i = 0; i < 90 && s.wall == null; i++) s = Step(s, towards);
            Assert.AreEqual(WallKind.Run, s.wall?.kind);
            Assert.Greater(s.wall.Value.plane.normal.x, 0.99f);
        }

        [Test]
        public void NobodyStaysOnTheWallsForEver()
        {
            // Two walls to bounce between, the shipped numbers, and every trick at once: jumps, dashes and grabbing hold.
            Object.DestroyImmediate(t);
            t = ScriptableObject.CreateInstance<MovementTuning>();
            Block(new(20, 0, -5000), new(40, 5000, 50000));
            Block(new(-220, 0, -5000), new(-200, 5000, 50000));
            foreach (var hang in new[] { false, true })
            {
                var s = Settle(Vector3.zero);
                float highest = 0, landed = 0;
                for (var i = 1; i < 60 * 20 && landed == 0; i++)
                {
                    s = Step(s, new MoveInput { wish = new(i / 40 % 2 == 0 ? 0.6f : -0.6f, 0.8f), sprint = true, jump = i % 12 == 1, dash = i % 40 == 20, hang = hang && i % 80 > 40 });
                    highest = Mathf.Max(highest, s.position.y);
                    if (i > 30 && s.onGround) landed = i * DT;
                }
                Assert.That(landed, Is.InRange(1f, 9f), "seconds in the air");
                Assert.Less(highest, 600);
            }
        }


        [Test]
        public void OutOfWallJumpsAJumpLetsGoAndDoubleJumps()
        {
            SideWall();
            var s = BesideWall(300);
            s.wallJumps = 0;
            s.airJumps = 1;
            var hop = Sprint;
            hop.jump = true;
            s = Step(Run(s, Sprint, 0.2f), hop);
            Assert.IsTrue(s.wall == null && s.airJumps == 0 && s.velocity.y > 0);
            Run(s, Sprint, 1, x => Assert.IsNull(x.wall));
        }

        [Test]
        public void AWallJumpGivesYourGripBackAndLettingGoDoesNot()
        {
            SideWall();
            var s = Run(BesideWall(600), Sprint, 1);
            Near(s.wallTime, 1, 0.05f);
            var away = new MoveInput { wish = Vector2.left };
            Assert.Greater(Step(s, away).wallTime, 0.9f);
            away.jump = true;
            Assert.AreEqual(0, Step(s, away).wallTime);
        }

        [Test]
        public void TouchingAWallIsEnoughToWallJump()
        {
            SideWall();
            var s = BesideWall(300);
            s.velocity = Vector3.zero;
            s = Step(s, None);
            Assert.IsNull(s.wall);
            s = Step(s, new MoveInput { jump = true });
            Assert.IsTrue(s.velocity.x < -250 && s.velocity.y > 250 && s.wallJumps == 2, $"{s.velocity}");
        }

        [Test]
        public void WallRunsHoldThenSlipFasterAndFaster()
        {
            SideWall();
            t.wallRunGravity = 900;
            t.wallRunFallSpeed = 400;
            var start = BesideWall(600);
            float first = 600 - Run(start, Sprint, 0.5f).position.y, all = 600 - Run(start, Sprint, 1.45f).position.y;
            Assert.That(first, Is.InRange(0, 12));
            Assert.That(all, Is.InRange(150, 220));
        }


        // ---- double jump ----

        [TestCase(0.1f)]
        [TestCase(0.35f)]
        [TestCase(0.6f)]
        public void DoubleJumpAddsItsHeightWhereverYouPressIt(float delay)
        {
            var jump = new MoveInput { jump = true };
            var s = Run(Step(Settle(Vector3.zero), jump), None, delay);
            var from = s.position.y;
            s = Step(s, jump);
            Assert.AreEqual(0, s.airJumps);
            var after = s.velocity.y;
            Assert.Less(Step(Step(s, None), jump).velocity.y, after, "jumped a third time");
            var apex = s.position.y;
            s = Run(s, None, 1.5f, x => apex = Mathf.Max(apex, x.position.y));
            Near(apex - from, 40, 0.5f);
            Assert.AreEqual(1, s.airJumps, "landing gives it back");
        }

        [Test]
        public void DoubleJumpTurnsYouTowardsTheStick()
        {
            var s = MovementState.At(new(0, 300, 0));
            s.velocity = new(0, 0, 300);
            s.airJumps = 1;
            s = Step(s, new MoveInput { wish = Vector2.right, jump = true });
            Assert.IsTrue(s.velocity.x > 290 && Mathf.Abs(s.velocity.z) < 10, $"{s.velocity}");
        }

        // ---- slide ----

        [Test]
        public void SlidingFromASprintBoostsThenGlides()
        {
            var start = Run(Settle(Vector3.zero), Sprint, 1);
            var s = Step(start, Slide);
            Assert.IsTrue(s.sliding);
            Near(Speed(s), 400 - 100 * DT, 0.05f);
            s = Run(s, Slide, 1, x => Assert.IsTrue(x.sliding));
            Near(Speed(s), 300 - 100 * DT, 0.5f);
            Assert.IsFalse(Step(s, Sprint).sliding);
            var again = Step(Step(Run(start, Slide, 0.1f), Sprint), Slide);
            Assert.IsTrue(again.sliding && Speed(again) < 400, "the boost has a cooldown");
        }

        [Test]
        public void CannotSlideFromAWalkButCanFromAStandstillWithASlideSpeed()
        {
            var slide = new MoveInput { wish = Vector2.up, slide = true };
            Assert.IsFalse(Step(Run(Settle(Vector3.zero), Forward, 1), slide).sliding);
            t.slideStartSpeed = t.slideMinSpeed = 0;
            t.slideSpeed = 400;
            var s = Step(Settle(Vector3.zero), new MoveInput { slide = true });
            Assert.IsTrue(s.sliding);
            Assert.Greater(s.velocity.z, 495);
        }

        [Test]
        public void SlideHoppingBuildsSpeedUpToTheCap()
        {
            var hop = Slide;
            hop.jump = true;
            var s = Run(Run(Settle(Vector3.zero), Sprint, 1), hop, 13, x => Assert.LessOrEqual(Speed(x), 1000.01f));
            Assert.Greater(Speed(s), 990);
        }

        [Test]
        public void SlidingDownhillSpeedsYouUp()
        {
            Ramp(100, 400, 30);
            var tan = Mathf.Tan(30 * Mathf.Deg2Rad);
            var s = MovementState.At(new(0, 200 * tan + 0.5f, 300));
            s.velocity = new(0, -300 * tan, -300);
            var landed = 0f;
            s = Run(s, new MoveInput { slide = true }, 0.3f, x =>
            {
                if (x.sliding && landed == 0) landed = Speed(x);
            });
            Assert.IsTrue(s.sliding && landed > 0);
            Assert.Greater(Speed(s), landed + 40);
        }

        // ---- dash, slam, grapple ----

        [Test]
        public void DashBurstsAndCostsACharge()
        {
            var s = Step(Settle(Vector3.zero), DashIn);
            Assert.IsNotNull(s.dash);
            Near(s.stamina, 2, 1e-3f);
            Near(Speed(s), 900, 1);
            s = Run(s, Forward, 12 * DT);
            Assert.IsNull(s.dash);
            Near(s.position.z, 180, 20);
            Assert.Greater(Speed(s), 400);
        }

        [Test]
        public void DashesRunOutAndRecharge()
        {
            var s = Settle(Vector3.zero);
            for (var i = 0; i < 3; i++)
            {
                s = Step(s, DashIn);
                Assert.IsNotNull(s.dash);
                s = Run(s, None, 15 * DT);
            }
            s = Step(s, DashIn);
            Assert.IsNull(s.dash);
            Assert.IsNotNull(Step(Run(s, None, 1), DashIn).dash);
        }

        [Test]
        public void DashJumpKeepsTheDashSpeed()
        {
            var s = Step(Step(Settle(Vector3.zero), DashIn), new MoveInput { wish = Vector2.up, jump = true });
            Assert.IsTrue(s.dash == null && s.velocity.y > 0 && Speed(s) >= 799);
        }

        [Test]
        public void SlamDropsStraightDownAndBouncesAJump()
        {
            var s = MovementState.At(new(0, 500, 0));
            s.velocity = new(300, 100, 0);
            s = Step(s, new MoveInput { slam = true });
            Assert.IsNotNull(s.slam);
            Assert.Less(Vector3.Distance(s.velocity, new(0, -2000, 0)), 1);
            for (var i = 0; i < 30 && !s.onGround; i++) s = Step(s, None);
            Assert.IsTrue(s.onGround && s.slam == null);
            Near(s.slamBounce.Value.speed, 632, 5);
            Assert.Greater(Step(s, new MoveInput { jump = true }).velocity.y, 600);
            Assert.IsNull(Run(s, None, 15 * DT).slamBounce);
        }

        [Test]
        public void GrappleHooksAWallAndPullsYouToIt()
        {
            Block(new(-500, 0, 1000), new(500, 1000, 1100));
            var grapple = new MoveInput { grapple = true, pitch = 0.3f };
            var s = Settle(Vector3.zero);
            var hookedAt = -1;
            for (var tick = 0; tick < 90; tick++)
            {
                s = Step(s, grapple);
                if (hookedAt < 0 && s.grapple is { attached: true }) hookedAt = tick;
            }
            Assert.That(hookedAt, Is.InRange(9, 13));
            Assert.IsTrue(s.position.z > 700 && s.position.y > 150, $"{s.position}");
            Assert.IsNull(Step(s, None).grapple);
        }

        [Test]
        public void GrappleMissesInTheOpenAndNeedsAFreshPress()
        {
            var up = new MoveInput { grapple = true, pitch = 1.5f };
            var s = Step(Settle(Vector3.zero), up);
            Assert.IsTrue(s.grapple is { hooked: false });
            s = Run(s, up, 1);
            Assert.IsNull(s.grapple);
            Assert.IsNotNull(Step(Step(s, None), up).grapple);
        }
    }
}
