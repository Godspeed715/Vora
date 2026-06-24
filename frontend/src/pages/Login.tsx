import { motion, AnimatePresence } from "motion/react";
import { Mail, Lock, CheckCircle2, User, Scissors } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { Input } from "../components/ui/Input";
import { Button } from "../components/ui/Button";
import { useState, FormEvent } from "react";
import { api } from "../lib/api";
import { useAppContext } from "../context/AppContext";

export default function Login() {
  const navigate = useNavigate();
  const [role, setRole] = useState<"student" | "provider" | null>(null);
  const { login } = useAppContext();
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    const formData = new FormData(e.currentTarget);
    const data = Object.fromEntries(formData.entries());

    try {
      const res = await api.login({ email: data["Email"] as string, password: data["Password"] as string });
      login(res.user);
      
      if (res.user.role === "provider") {
        navigate("/provider");
      } else if (res.user.role === "admin") {
        navigate("/admin");
      } else {
        navigate("/dashboard");
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95, filter: "blur(10px)" }}
      animate={{ opacity: 1, scale: 1, filter: "blur(0px)" }}
      transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
      className="w-full relative max-w-lg mx-auto"
    >
      {/* Extra floating UI element requested */}
      <motion.div 
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ delay: 0.8, duration: 0.6 }}
        className="absolute -right-12 -top-12 hidden lg:flex items-center gap-3 bg-card-darker border border-white/5 rounded-full pl-2 pr-4 py-2 shadow-2xl z-20"
      >
        <img src="https://i.pravatar.cc/150?u=4" className="w-8 h-8 rounded-full border border-brand-green" alt="" />
        <div>
          <p className="text-xs text-white font-medium flex items-center gap-1">Sarah Palmer <CheckCircle2 className="w-3 h-3 text-brand-green fill-brand-green/20" /></p>
          <p className="text-[10px] text-neutral-500">Available at 2:00 PM</p>
        </div>
      </motion.div>

      <div className="relative rounded-3xl xs:rounded-[2.5rem] bg-card-dark p-5 xs:p-8 sm:p-10 shadow-2xl border border-white/[0.04] backdrop-blur-2xl overflow-hidden min-h-[400px] flex flex-col justify-center">
        {/* Inner subtle glow */}
        <div className="absolute inset-0 rounded-3xl xs:rounded-[2.5rem] shadow-[inset_0_1px_1px_rgba(255,255,255,0.05)] pointer-events-none" />

        <AnimatePresence mode="wait">
          {!role ? (
            <motion.div
              key="role-selection"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="flex flex-col gap-6"
            >
              <div className="text-center mb-4">
                <h2 className="text-3xl font-display font-semibold mb-2">Welcome</h2>
                <p className="text-neutral-400 text-sm">How would you like to continue?</p>
              </div>

              <button 
                onClick={() => setRole("student")}
                className="group flex flex-col xs:flex-row items-center xs:items-start text-center xs:text-left gap-3 xs:gap-4 p-4 xs:p-6 rounded-2xl border border-white/5 bg-bg-darkest hover:border-brand-green/50 hover:bg-white/5 hover:scale-[1.01] transition-all w-full"
              >
                <div className="w-12 h-12 rounded-full bg-white/5 flex items-center justify-center group-hover:bg-brand-green/10 transition-colors shrink-0">
                  <User className="w-6 h-6 text-white group-hover:text-brand-green transition-colors" />
                </div>
                <div className="min-w-0">
                  <h3 className="font-semibold text-lg">Student</h3>
                  <p className="text-sm text-neutral-400">Book appointments & manage schedule</p>
                </div>
              </button>

              <button 
                onClick={() => setRole("provider")}
                className="group flex flex-col xs:flex-row items-center xs:items-start text-center xs:text-left gap-3 xs:gap-4 p-4 xs:p-6 rounded-2xl border border-white/5 bg-bg-darkest hover:border-blue-400/50 hover:bg-white/5 hover:scale-[1.01] transition-all w-full"
              >
                <div className="w-12 h-12 rounded-full bg-white/5 flex items-center justify-center group-hover:bg-blue-500/10 transition-colors shrink-0">
                  <Scissors className="w-6 h-6 text-white group-hover:bg-blue-500/10 transition-colors" />
                </div>
                <div className="min-w-0">
                  <h3 className="font-semibold text-lg">Provider</h3>
                  <p className="text-sm text-neutral-400">Manage bookings & availability</p>
                </div>
              </button>
            </motion.div>
          ) : (
            <motion.div
              key="login-form"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
            >
              <button 
                onClick={() => setRole(null)}
                className="text-sm text-neutral-500 hover:text-white mb-6 transition-colors flex items-center gap-2"
              >
                ← Back
              </button>
              
              <div className="mb-10 text-center">
                <h2 className="text-3xl font-display font-semibold mb-2">
                  {role === "student" ? "Student Login" : "Provider Login"}
                </h2>
                <p className="text-neutral-400 text-sm">
                  Welcome back. Please enter your details.
                </p>
              </div>

              {error && (
                <div className="mb-2 px-4 py-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm text-center">
                  {error}
                </div>
              )}

              <form className="space-y-4" onSubmit={handleLogin}>
                <Input
                  type="email"
                  name="Email"
                  title="Email Address"
                  icon={<Mail className="w-5 h-5" />}
                  autoComplete="email"
                />
                <Input
                  type="password"
                  name="Password"
                  title="Password"
                  icon={<Lock className="w-5 h-5" />}
                  autoComplete="current-password"
                />

                <div className="flex flex-wrap gap-3 items-center justify-between mt-6 text-sm py-2">
                  <label className="flex items-center gap-2 cursor-pointer group">
                    <div className="relative flex items-center justify-center w-5 h-5 rounded bg-white/5 border border-white/10 group-hover:border-white/30 transition-colors">
                      <input type="checkbox" className="absolute opacity-0 w-full h-full cursor-pointer peer" />
                      <div className="w-2.5 h-2.5 rounded-[2px] bg-brand-green scale-0 transition-transform peer-checked:scale-100" />
                    </div>
                    <span className="text-neutral-400 group-hover:text-neutral-300 transition-colors">Remember Me</span>
                  </label>
                  <button type="button" className="text-neutral-400 hover:text-white transition-colors">
                    Forgot Password?
                  </button>
                </div>

                <div className="pt-4">
                  <Button type="submit" className="w-full h-14 text-base font-semibold" size="lg" disabled={loading}>
                    {loading ? "Signing in..." : "Sign In"}
                  </Button>
                </div>
              </form>

              {/* Demo credentials hint */}
              <div className="mt-6 p-4 rounded-2xl bg-white/[0.03] border border-white/5 text-center">
                <p className="text-xs text-neutral-500 font-medium uppercase tracking-wider mb-2">Demo Accounts</p>
                <div className="text-xs text-neutral-400 space-y-1">
                  <p><span className="text-white">Student:</span> temi@campus.edu / pass456</p>
                  <p><span className="text-white">Provider:</span> yinka@campus.edu / pass123</p>
                  <p><span className="text-white">Admin:</span> admin@campus.edu / adminpass</p>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <motion.p 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.8 }}
        className="mt-8 text-center text-sm text-neutral-500"
      >
        Don't have an account?{" "}
        <Link to="/register" className="text-white hover:text-brand-green font-medium transition-colors">
          Create Account
        </Link>
      </motion.p>
    </motion.div>
  );
}
