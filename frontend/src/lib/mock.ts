/**
 * Mock helpers — kept only for schedule generation during the transition.
 * Notifications and provider data now come from the real API.
 */

/**
 * Generate a 14-day schedule with hourly time slots.
 * Used by ProviderProfile as a fallback if the API availability
 * hasn't been loaded yet.
 */
export const generateSchedule = () => {
  const schedule = [];
  const today = new Date();
  
  for (let i = 0; i < 14; i++) {
    const date = new Date(today);
    date.setDate(date.getDate() + i);
    
    // Skip Sundays
    if (date.getDay() === 0) continue;

    const formattedDate = date.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
    
    // Generate slots between 8 AM and 8 PM (matching DB availability)
    const slots = [];
    const availableHours = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19];
    
    availableHours.forEach(hour => {
      // 70% chance the slot is available
      if (Math.random() > 0.3) {
        const timeString = `${hour > 12 ? hour - 12 : hour}:00 ${hour >= 12 ? 'PM' : 'AM'}`;
        slots.push({ id: `${i}-${hour}`, time: timeString, available: true });
      }
    });

    schedule.push({
      date: formattedDate,
      fullDate: date,
      slots
    });
  }
  return schedule;
};
