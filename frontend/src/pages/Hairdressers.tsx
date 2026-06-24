import { useState } from "react";
import { useAppContext } from "../context/AppContext";
import { Star, Search } from "lucide-react";
import { Button } from "../components/ui/Button";
import { Link } from "react-router-dom";
import { Input } from "../components/ui/Input";

export default function Hairdressers() {
  const { providers } = useAppContext();
  const allHairdressers = providers.filter(p => p.type === "hairdresser");
  const [searchTerm, setSearchTerm] = useState("");
  const [serviceFilter, setServiceFilter] = useState("All");

  const specialties = ["All", ...Array.from(new Set(allHairdressers.map(b => b.specialty)))];

  const filteredHairdressers = allHairdressers.filter(h => {
    const matchesSearch = h.name.toLowerCase().includes(searchTerm.toLowerCase());
    const matchesService = serviceFilter === "All" || h.specialty === serviceFilter;
    return matchesSearch && matchesService;
  });

  return (
    <div className="flex flex-col gap-10">
       <header className="border-b border-white/10 pb-8 flex flex-col sm:flex-row sm:justify-between sm:items-end gap-6">
         <div>
            <h1 className="text-4xl font-display font-medium tracking-tight mb-2 text-rose-400">Stylists & Braiders</h1>
            <p className="text-neutral-400">Discover premium styling, locs, and treatments.</p>
         </div>
       </header>

       <div className="flex flex-col sm:flex-row gap-4 max-w-3xl">
         <div className="flex-1">
           <Input 
             type="text"
             name="search"
             placeholder="Search stylists..."
             value={searchTerm}
             onChange={(e) => setSearchTerm(e.target.value)}
             icon={<Search className="w-5 h-5 text-rose-400" />}
             className="!rounded-2xl"
             hideTitle={true}
           />
         </div>
          <div className="flex gap-2 overflow-x-auto pb-2 sm:pb-0 no-scrollbar shrink-0">
            {specialties.map(spec => (
              <button
                key={spec}
                onClick={() => setServiceFilter(spec)}
                className={`px-4 py-3 rounded-2xl text-sm font-medium whitespace-nowrap transition-all duration-300 ${serviceFilter === spec ? 'bg-rose-400 text-black scale-[1.02]' : 'bg-white/5 text-neutral-400 hover:bg-white/10 hover:text-white hover:scale-[1.02]'}`}
              >
                {spec}
              </button>
            ))}
          </div>
        </div>

        <div className="columns-1 md:columns-2 lg:columns-3 gap-6 space-y-6">
           {filteredHairdressers.length > 0 ? filteredHairdressers.map((stylist, index) => (
              <div key={stylist.id} className="break-inside-avoid bg-card-dark rounded-[2.5rem] overflow-hidden border border-white/5 hover:border-rose-400/30 hover:shadow-[0_0_40px_rgba(251,113,133,0.1)] duration-500 ease-out transition-all group relative">
                 <div className="relative aspect-[3/4] overflow-hidden">
                    {/* Replaced generic avatar size with a larger one for a better lookbook feel */}
                    <img src={stylist.image.replace('150', '400')} className="w-full h-full object-cover group-hover:scale-110 duration-700 transition-transform" alt={stylist.name} />
                    <div className="absolute inset-0 bg-gradient-to-t from-bg-darkest via-bg-darkest/40 to-transparent" />
                    
                    <div className="absolute top-4 right-4">
                       <div className={`px-3 py-1.5 rounded-full text-[10px] font-bold tracking-wider uppercase backdrop-blur-md ${stylist.available ? 'bg-rose-400/20 text-rose-300 border border-rose-400/30' : 'bg-black/40 text-neutral-300 border border-white/20'}`}>
                          {stylist.available ? 'Available' : 'Booked'}
                       </div>
                    </div>

                    <div className="absolute bottom-0 left-0 w-full p-6">
                       <h3 className="text-2xl font-display font-semibold text-white mb-1 group-hover:text-rose-400 duration-300 transition-colors">{stylist.name}</h3>
                       <p className="text-rose-200/70 text-sm mb-3 font-medium">{stylist.specialty}</p>

                       <div className="flex items-center gap-2 mb-6 text-sm font-medium">
                          <Star className="w-4 h-4 text-rose-400 fill-rose-400" />
                          <span className="text-white">{stylist.rating}</span> <span className="text-neutral-400 font-normal">({stylist.reviews} reviews)</span>
                       </div>

                       <div className="flex gap-3 sm:opacity-0 sm:translate-y-4 group-hover:opacity-100 group-hover:translate-y-0 transition-all duration-500">
                          <Link to={`/provider/${stylist.id}`} className="flex-1">
                             <Button variant="outline" className="w-full text-xs h-11 rounded-xl bg-black/40 backdrop-blur-sm border-white/20 hover:bg-white hover:text-black">Profile</Button>
                          </Link>
                          <Link to={`/provider/${stylist.id}`} className="flex-1">
                             <Button className="w-full text-xs h-11 rounded-xl bg-rose-400 text-black hover:bg-rose-300 shadow-[0_0_20px_rgba(251,113,133,0.3)]">Book</Button>
                          </Link>
                       </div>
                    </div>
                 </div>
              </div>
          )) : (
            <div className="col-span-full py-16 text-center text-neutral-400">
               <Search className="w-8 h-8 opacity-20 mx-auto mb-4" />
               <p>No stylists found matching your criteria.</p>
            </div>
          )}
       </div>
    </div>
  );
}
