import { Outlet, Link, useLocation } from "react-router-dom";
import { motion, AnimatePresence } from "motion/react";
import { cn } from "../lib/utils";
import { Bell, LayoutDashboard, Scissors, Sparkles, CalendarDays } from "lucide-react";
import { useAppContext } from "../context/AppContext";

export default function MainLayout() {
  const location = useLocation();
  const { user } = useAppContext();

  let navItems = [
    { label: "Home", path: "/dashboard", icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
    { label: "Barbers", path: "/barbers", icon: <Scissors className="w-3.5 h-3.5" /> },
    { label: "Stylists", path: "/hairdressers", icon: <Sparkles className="w-3.5 h-3.5" /> },
    { label: "Bookings", path: "/appointments", icon: <CalendarDays className="w-3.5 h-3.5" /> },
  ];

  if (user?.role === "admin") {
    navItems = [
      { label: "Admin Portal", path: "/admin", icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
    ];
  } else if (user?.role === "provider") {
    navItems = [
      { label: "My Shop", path: "/provider", icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
      { label: "My Appointments", path: "/appointments", icon: <CalendarDays className="w-3.5 h-3.5" /> },
    ];
  }

  // Get first letter of user's name for avatar fallback
  const avatarLetter = user?.name?.charAt(0).toUpperCase() || "?";

  return (
    <div className="min-h-screen bg-bg-darkest text-white selection:bg-brand-green selection:text-black">
      {/* Top Floating Navigation */}
      <div className="fixed top-2 xs:top-4 left-0 w-full z-50 flex justify-center px-2 xs:px-4 pointer-events-none">
        <motion.nav
          initial={{ y: -50, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
          className="pointer-events-auto flex items-center justify-between px-2 xs:px-3 md:px-5 py-2 xs:py-2.5 bg-card-dark/90 backdrop-blur-2xl border border-white/10 rounded-full shadow-[0_8px_32px_rgba(0,0,0,0.5)] w-full max-w-6xl"
        >
          {/* Logo */}
          <Link to="/dashboard" className="shrink-0 flex items-center">
            <div className="w-7 h-7 xs:w-8 xs:h-8 rounded-full bg-white flex items-center justify-center">
              <span className="text-black font-display font-bold text-sm">C</span>
            </div>
          </Link>

          {/* Primary Navigation */}
          <div className="flex items-center gap-0.5 bg-black/40 p-0.5 rounded-full border border-white/5 mx-1 xs:mx-2 overflow-x-auto no-scrollbar">
            {navItems.map(item => {
              const isActive = location.pathname === item.path ||
                (item.path !== "/dashboard" && location.pathname.startsWith(item.path));
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={cn(
                    "relative flex items-center gap-1 xs:gap-1.5 px-2 xs:px-3 py-1.5 xs:py-2 rounded-full text-[10px] xs:text-xs font-medium transition-colors whitespace-nowrap",
                    isActive ? "text-white" : "text-neutral-400 hover:text-white"
                  )}
                >
                  {isActive && (
                    <motion.div
                      layoutId="nav-indicator"
                      className="absolute inset-0 bg-white/10 rounded-full"
                      transition={{ type: "spring", bounce: 0.2, duration: 0.6 }}
                    />
                  )}
                  <span className="relative z-10">{item.icon}</span>
                  <span className="relative z-10 hidden xs:inline">{item.label}</span>
                </Link>
              );
            })}
          </div>

          {/* Right Section */}
          <div className="flex items-center gap-1 xs:gap-2 shrink-0">
            <Link
              to="/notifications"
              className="relative p-2 xs:p-2.5 text-neutral-400 hover:text-white transition-colors bg-white/5 rounded-full border border-white/5 hover:border-white/20"
            >
              <Bell className="w-3.5 h-3.5 xs:w-4 xs:h-4" />
              <span className="absolute top-1 right-1.5 w-1.5 h-1.5 rounded-full bg-brand-green border-[2px] border-card-dark" />
            </Link>

            {/* Profile avatar — shows user's initial, links to profile page */}
            <Link
              to="/profile"
              className="w-7 h-7 xs:w-8 xs:h-8 rounded-full border border-white/10 hover:border-brand-green transition-colors overflow-hidden shrink-0 bg-brand-green/20 flex items-center justify-center"
            >
              <span className="text-brand-green font-bold text-xs xs:text-sm font-display">
                {avatarLetter}
              </span>
            </Link>
          </div>
        </motion.nav>
      </div>

      {/* Main Content Area */}
      <main className="pt-20 xs:pt-24 pb-8 xs:pb-16 px-3 xs:px-5 lg:px-8 max-w-[1400px] mx-auto min-h-screen">
        <AnimatePresence mode="wait">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 10, filter: "blur(4px)" }}
            animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
            exit={{ opacity: 0, y: -10, filter: "blur(4px)" }}
            transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
            className="page-transition"
          >
            <Outlet />
          </motion.div>
        </AnimatePresence>
      </main>
    </div>
  );
}
