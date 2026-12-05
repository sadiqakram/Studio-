/* Deterministic frame adapter for GSAP and Lottie.
 * The caller owns the animation data, timing and dimensions. No autoplay.
 * Browser globals are the pinned local distributions, never CDN scripts. */
export function gsapTrack(build) {
  const timeline = window.gsap.timeline({paused:true});
  build(timeline);
  if (!Number.isFinite(timeline.totalDuration()) || timeline.totalDuration() <= 0) {
    timeline.kill(); throw new Error("Finite, nonempty GSAP timeline required");
  }
  return {
    seek(seconds) {
      if (!Number.isFinite(seconds)) throw new Error("Invalid time");
      timeline.totalTime(0,true);
      timeline.totalTime(Math.max(0,Math.min(timeline.totalDuration(),seconds)),true);
    },
    duration:timeline.totalDuration(),
    destroy(){timeline.kill();}
  };
}
export async function lottieTrack(container,data) {
  if (!(data.fr>0 && data.op>data.ip)) throw new Error("Invalid Lottie frame range");
  const animation=window.lottie.loadAnimation({
    container,renderer:"svg",autoplay:false,loop:false,
    animationData:structuredClone(data),
    rendererSettings:{progressiveLoad:false,preserveAspectRatio:"xMidYMid meet"}
  });
  await new Promise((resolve,reject)=>{
    if(animation.isLoaded){resolve();return;}
    animation.addEventListener("DOMLoaded",resolve);
    animation.addEventListener("data_failed",()=>reject(new Error("Lottie load failed")));
    animation.addEventListener("error",()=>reject(new Error("Lottie renderer failed")));
  });
  animation.setSubframe(false);
  return {
    seek(seconds) {
      if (!Number.isFinite(seconds)) throw new Error("Invalid time");
      const frame=Math.max(0,Math.min(data.op-data.ip-1,Math.floor(seconds*data.fr+1e-7)));
      animation.goToAndStop(0,true);
      animation.goToAndStop(frame,true);
    },
    duration:(data.op-data.ip)/data.fr,
    destroy(){animation.destroy();}
  };
}
export function createFrameClock({fps,tracks}) {
  if (!Number.isFinite(fps)||fps<=0) throw new Error("Invalid frame rate");
  return {
    seek(frame) {
      if (!Number.isInteger(frame)||frame<0) throw new Error("Frame must be nonnegative integer");
      for (const track of tracks) track.seek(frame/fps);
    },
    destroy(){for(const track of tracks) track.destroy();}
  };
}
