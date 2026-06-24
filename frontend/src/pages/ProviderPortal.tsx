import { useState, useEffect } from "react";
import { Button } from "../components/ui/Button";
import { Clock, CheckSquare, XCircle, Grid2x2 } from "lucide-react";
import { api } from "../lib/api";
import { useAppContext } from "../context/AppContext";

export default function ProviderPortal() {
  const { user } = useAppContext();
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getProviderDashboard()
      .then(setStats)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const statCards = stats ? [
    { icon: <CheckSquare className="w-5 h-5" />, iconBg: "bg-brand-green/10", iconColor: "text-brand-green", value: stats.today_bookings, label: "Today's Bookings" },
    { icon: <Clock className="w-5 h-5" />, iconBg: "bg-blue-500/10", iconColor: "text-blue-400", value: stats.pending_requests, label: "Pending Requests" },
    { icon: <Grid2x2 className="w-5 h-5" />, iconBg: "bg-purple-500/10", iconColor: "text-purple-400", value: stats.available_slots, label: "Available Slots" },
    { icon: <XCircle className="w-5 h-5" />, iconBg: "bg-red-500/10", iconColor: "text-red-400", value: stats.cancellations, label: "Cancellations" },
  ] : [];

  return (
    <div className="flex flex-col gap-10">
       <header className="border-b border-white/10 pb-8 flex flex-col sm:flex-row sm:justify-between items-start sm:items-end gap-6">
         <div>
            <h1 className="text-4xl font-display font-medium tracking-tight mb-2">Provider Dashboard</h1>
            <p className="text-neutral-400">Welcome back, {user?.name || "Provider"}. View your schedule and manage bookings.</p>
         </div>
       </header>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 xs:gap-4">
           {loading ? (
             Array.from({ length: 4 }).map((_, i) => (
               <div key={i} className="bg-card-dark p-4 xs:p-6 rounded-2xl xs:rounded-[2rem] border border-white/5 animate-pulse">
                 <div className="w-10 h-10 bg-white/5 rounded-full mb-4" />
                 <div className="h-8 bg-white/5 rounded mb-2 w-12" />
                 <div className="h-4 bg-white/5 rounded w-24" />
               </div>
             ))
           ) : statCards.map((card, i) => (
             <div key={i} className="bg-card-dark p-4 xs:p-6 rounded-2xl xs:rounded-[2rem] border border-white/5 hover:scale-[1.02] transition-transform duration-300 flex flex-col justify-between">
               <div className={`w-10 h-10 ${card.iconBg} rounded-full flex items-center justify-center ${card.iconColor} mb-4 shrink-0`}>{card.icon}</div>
               <div>
                  <p className="text-2xl xs:text-3xl font-display font-bold">{card.value}</p>
                  <p className="text-xs xs:text-sm text-neutral-400">{card.label}</p>
               </div>
             </div>
           ))}
        </div>

        <div className="bg-card-dark rounded-3xl xs:rounded-[2.5rem] border border-white/5 p-4 xs:p-8">
           <h2 className="text-xl xs:text-2xl font-display font-semibold mb-6">Today's Timeline</h2>
           {stats?.timeline && stats.timeline.length > 0 ? (
             <div className="flex flex-col gap-0 border-l border-white/10 ml-2 xs:ml-4 py-2">
                {stats.timeline.map((slot: any, i: number) => {
                  const isActive = slot.status === "confirmed";
                  const isCompleted = slot.status === "completed";
                  let timeStr = slot.scheduled_at;
                  try {
                    const dt = new Date(slot.scheduled_at);
                    timeStr = dt.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", hour12: true });
                  } catch { /* ignore */ }

                  return (
                    <div key={i} className="relative pl-6 xs:pl-8 pb-6 xs:pb-8 last:pb-0">
                      <div className={`absolute -left-[7px] xs:-left-2 top-0 w-3.5 h-3.5 xs:w-4 xs:h-4 rounded-full border-[3px] border-card-dark ${isActive ? 'bg-brand-green' : isCompleted ? 'bg-white' : 'bg-neutral-600'}`} />
                      <p className="text-xs xs:text-sm font-medium mb-2 -mt-1 text-neutral-400">{timeStr}</p>
                      <div className={`p-3.5 xs:p-4 rounded-xl xs:rounded-2xl border hover:scale-[1.01] transition-transform duration-300 ${isActive ? 'bg-brand-green/5 border-brand-green/20' : 'bg-white/5 border-white/5'}`}>
                         <p className={`font-semibold text-sm xs:text-base ${isActive ? 'text-brand-green' : 'text-white'}`}>{slot.student_name}</p>
                         <p className="text-xs xs:text-sm text-neutral-400 mt-1">{slot.service}</p>
                      </div>
                    </div>
                  );
                })}
             </div>
           ) : (
             <div className="text-center py-12 text-neutral-400">
               <p>No appointments scheduled for today.</p>
               <p className="text-sm mt-2 text-neutral-500">Your bookings will appear here on the scheduled day.</p>
             </div>
           )}
        </div>
    </div>
  );
}
