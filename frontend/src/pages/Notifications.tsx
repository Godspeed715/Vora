import { useEffect, useState } from "react";
import { useAppContext } from "../context/AppContext";
import { Check, Info, BellOff, AlertTriangle } from "lucide-react";
import { api } from "../lib/api";

export default function Notifications() {
  const { notifications, refreshNotifications } = useAppContext();

  const handleMarkRead = async (id: string) => {
    try {
      await api.markNotificationRead(id);
      await refreshNotifications();
    } catch (err) {
      console.error(err);
    }
  };

  const getIcon = (type: string) => {
    switch (type) {
      case "success": return <Check className="w-5 h-5" />;
      case "error": return <AlertTriangle className="w-5 h-5" />;
      default: return <Info className="w-5 h-5" />;
    }
  };

  const getIconStyle = (type: string) => {
    switch (type) {
      case "success": return "bg-brand-green/20 text-brand-green";
      case "error": return "bg-red-500/20 text-red-400";
      default: return "bg-blue-500/20 text-blue-400";
    }
  };

  return (
    <div className="flex flex-col gap-10 max-w-3xl mx-auto">
       <header className="border-b border-white/10 pb-8 flex justify-between items-end">
         <div>
            <h1 className="text-4xl font-display font-medium tracking-tight mb-2">Notifications</h1>
            <p className="text-neutral-400">Updates regarding your appointments.</p>
         </div>
       </header>

       <div className="flex flex-col gap-4">
          {notifications.length > 0 ? (
             notifications.map(n => (
              <div 
                key={n.id} 
                className={`p-6 rounded-[2rem] border transition-colors flex gap-5 cursor-pointer ${n.unread ? 'bg-card-dark border-white/10' : 'bg-bg-darkest border-white/5'}`}
                onClick={() => n.unread && handleMarkRead(n.id)}
              >
                 <div className={`w-10 h-10 rounded-full flex flex-shrink-0 items-center justify-center mt-1 ${getIconStyle(n.type)}`}>
                    {getIcon(n.type)}
                 </div>
                 <div className="flex-1">
                   <div className="flex items-start justify-between gap-4">
                     <h3 className="text-lg font-medium mb-1">{n.title}</h3>
                     {n.unread && (
                       <span className="w-2.5 h-2.5 rounded-full bg-brand-green shrink-0 mt-2" />
                     )}
                   </div>
                   <p className="text-neutral-400 text-sm leading-relaxed mb-3">{n.message}</p>
                   <p className="text-xs font-semibold tracking-wider uppercase text-neutral-500">{n.time}</p>
                 </div>
              </div>
            ))
          ) : (
            <div className="flex flex-col items-center justify-center py-20 text-center">
              <div className="w-20 h-20 bg-white/5 rounded-full flex items-center justify-center mb-6 border border-white/[0.05]">
                <BellOff className="w-8 h-8 text-neutral-500" />
              </div>
              <h3 className="text-xl font-display font-medium mb-2 text-white">You're all caught up</h3>
              <p className="text-neutral-400 text-sm max-w-sm">
                No new notifications at the moment. We'll let you know when there are updates to your bookings.
              </p>
            </div>
          )}
       </div>
    </div>
  );
}
