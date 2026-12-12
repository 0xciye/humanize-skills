import { Sparkles, Zap, MoreHorizontal } from "lucide-react";

export function Dashboard() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-500 via-purple-500 to-pink-500">
      <span className="rounded-full px-3 text-xs uppercase tracking-widest animate-pulse">New</span>
      <div className="grid grid-cols-4 gap-4">
        <div className="rounded-full shadow-[0_0_30px_#a855f7]">12,483</div>
        <div className="rounded-full">94.2% <span>+12% this week</span></div>
        <div className="rounded-full">$48.2K</div>
        <div className="rounded-full">1,204</div>
      </div>
      <ul>
        <li>Sarah Chen updated a document, 2 hours ago</li>
        <li>johndoe@example.com joined</li>
      </ul>
      <button onClick={() => {}}><MoreHorizontal /></button>
      <div onClick={() => alert("hi")}>Explore</div>
      <p>No data available</p>
      <Sparkles /> <Zap />
    </div>
  );
}
