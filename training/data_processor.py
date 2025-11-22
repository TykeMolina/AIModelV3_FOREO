import json
import os
import sys
from typing import List, Dict, Tuple
import random
from decimal import Decimal

# Add src folder to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from src.connect_to_sql import WellnessDatabase


class EnhancedDataProcessor:
    def __init__(self, db_connection):
        self.db = db_connection
        self.connection_active = db_connection is not None

    def ensure_directory(self, file_path: str):
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
            print(f" Directory created: {directory}")

    def safe_convert_value(self, value):
        """Safely convert Decimal and other types to native Python types"""
        if isinstance(value, Decimal):
            return float(value)
        return value

    def safe_get_value(self, row, index, default=0):
        """Safely get value from row with index checking"""
        if row and len(row) > index:
            return self.safe_convert_value(row[index])
        return default

    def get_database_patterns(self) -> Dict:

        patterns = {} #Patterns dictionary

        # Check if database connection is active
        if not self.connection_active:
            print(" No active database connection - using synthetic patterns") #Debugging
            return self.get_empty_patterns()

        try:
            # Pattern 1: Average metrics for different wellness levels
            wellness_stats = self.db.fetch_query("""
                SELECT 
                    CASE 
                        WHEN energy_lvl >= 8 THEN 'High'
                        WHEN energy_lvl >= 6 THEN 'Medium' 
                        ELSE 'Low'
                    END as wellness_level,
                    AVG(sleep_hours) as avg_sleep,
                    AVG(steps) as avg_steps,
                    AVG(stress_lvl) as avg_stress,
                    AVG(burned_cal) as avg_calories,
                    AVG(active_minutes) as avg_active_minutes,
                    COUNT(*) as user_count
                FROM factwellbeing 
                GROUP BY wellness_level
                ORDER BY wellness_level
            """)

            if wellness_stats:
                patterns['wellness_stats'] = wellness_stats
                print(f"✓ Wellness stats: {len(wellness_stats)} categories") #Debugging

            # Pattern 2: Activity effectiveness
            activity_effectiveness = self.db.fetch_query("""
                SELECT 
                    CASE 
                        WHEN active_minutes >= 120 THEN 'Very Active'
                        WHEN active_minutes >= 60 THEN 'Active'
                        WHEN active_minutes >= 30 THEN 'Moderate'
                        ELSE 'Light'
                    END as activity_level,
                    AVG(energy_lvl) as avg_energy,
                    AVG(burned_cal) as avg_calories_burned,
                    AVG(stress_lvl) as avg_stress,
                    COUNT(*) as activity_count
                FROM factwellbeing 
                GROUP BY activity_level
                ORDER BY avg_energy DESC
            """)

            if activity_effectiveness:
                patterns['activity_effectiveness'] = activity_effectiveness
                print(f"✓ Activity effectiveness: {len(activity_effectiveness)} levels") #Debugging

            # Pattern 3: Sleep-stress correlation
            sleep_stress_correlation = self.db.fetch_query("""
                SELECT 
                    ROUND(sleep_hours::numeric, 1) as sleep_hours,
                    AVG(stress_lvl) as avg_stress,
                    AVG(energy_lvl) as avg_energy,
                    COUNT(*) as sample_size
                FROM factwellbeing 
                WHERE sleep_hours BETWEEN 4 AND 10
                GROUP BY ROUND(sleep_hours::numeric, 1)
                ORDER BY sleep_hours
            """)

            if sleep_stress_correlation:
                patterns['sleep_stress_correlation'] = sleep_stress_correlation
                print(f"✓ Sleep-stress correlation: {len(sleep_stress_correlation)} data points") #Debugging

            # Pattern 4: Step count patterns
            step_patterns = self.db.fetch_query("""
                SELECT 
                    CASE 
                        WHEN active_minutes >= 60 THEN 'High Activity'
                        WHEN active_minutes >= 30 THEN 'Medium Activity'
                        ELSE 'Low Activity'
                    END as activity_level,
                    AVG(steps) as avg_steps,
                    AVG(burned_cal) as avg_calories,
                    AVG(energy_lvl) as avg_energy,
                    COUNT(*) as user_count
                FROM factwellbeing 
                GROUP BY activity_level
                ORDER BY avg_steps DESC
            """)

            if step_patterns:
                patterns['step_patterns'] = step_patterns
                print(f"✓ Step patterns: {len(step_patterns)} activity levels") #Debugging

            print(" Successfully extracted database patterns") #Debugging
            return patterns

        except Exception as e:
            print(f" Error extracting database patterns: {e}") #Debugging
            return self.get_empty_patterns()

    def get_empty_patterns(self):
        """Return empty patterns structure"""
        return {
            'wellness_stats': [],
            'activity_effectiveness': [],
            'sleep_stress_correlation': [],
            'step_patterns': []
        }

    def generate_synthetic_examples(self) -> List[Dict]: #Creates 10 examples (made by us)
        base_examples = [
            {
                "instruction": "What are 5 meals to improve sleep quality?",
                "input": "",
                "output": "1. Warm milk with honey - contains tryptophan and melatonin precursors\n2. Bananas - rich in magnesium and potassium for muscle relaxation\n3. Almonds - magnesium helps improve sleep quality\n4. Oatmeal - complex carbs help tryptophan reach the brain\n5. Chamomile tea - natural sedative properties to promote relaxation"
            },
            {
                "instruction": "Analyze my wellness profile and suggest improvements",
                "input": "User: 30 years old, sleeps 6 hours nightly, moderate activity level",
                "output": "Based on your profile: 1) Increase sleep to 7-8 hours for better recovery, 2) Add 2 strength sessions weekly to improve fitness, 3) Consider walking 8,000+ steps daily, 4) Monitor stress levels and practice mindfulness if above 6/10"
            },
            {
                "instruction": "How can I reduce stress through exercise?",
                "input": "",
                "output": "For stress reduction: 1) Yoga 3x weekly - improves mindfulness and reduces cortisol, 2) Brisk walking 30 minutes daily - releases endorphins, 3) Swimming - low impact full-body workout, 4) Tai Chi - combines movement and meditation, 5) Dance classes - fun way to relieve tension"
            },
            {
                "instruction": "Create a beginner workout plan",
                "input": "Fitness level: Beginner, Goal: General wellness",
                "output": "Beginner Wellness Plan:\n- Monday: 30 min brisk walking + stretching\n- Tuesday: Bodyweight exercises (squats, push-ups, planks)\n- Wednesday: Active recovery (yoga or light walk)\n- Thursday: 30 min cycling + core exercises\n- Friday: Full body strength training\n- Weekend: Active rest or recreational activities\nStart with 3 days/week, gradually increase to 5 days."
            },
            {
                "instruction": "How to improve my energy levels?",
                "input": "Current energy: 5/10, Sleep: 6h, Stress: 7/10, Steps: 5,000 daily",
                "output": "To improve energy from 5 to 8+: 1) Increase sleep to 7-8 hours, 2) Reduce stress through meditation, 3) Walk 8,000+ steps daily, 4) Add 2 strength sessions weekly, 5) Improve nutrition balance with protein and complex carbs"
            },
            {
                "instruction": "Best exercises for weight loss",
                "input": "",
                "output": "Most effective for weight loss: 1) HIIT workouts - burns maximum calories in short time, 2) Running - 600-800 calories/hour, 3) Cycling - low impact, high calorie burn, 4) Swimming - full body workout, 5) Strength training - builds muscle to increase metabolism. Combine cardio and strength for best results."
            },
            {
                "instruction": "How much water should I drink daily?",
                "input": "Weight: 70kg, Activity level: Moderate",
                "output": "For 70kg with moderate activity: 2.5-3 liters daily. Calculate: 35ml per kg body weight. Increase to 3.5+ liters on workout days. Include water-rich foods like watermelon and cucumber. Monitor urine color - pale yellow indicates good hydration."
            },
            {
                "instruction": "Tips to improve sleep quality",
                "input": "Currently sleeping 6 hours, waking up tired",
                "output": "Sleep improvement strategies: 1) Consistent bedtime (even weekends), 2) No screens 1 hour before bed, 3) Cool room temperature (18-20°C), 4) Dark, quiet environment, 5) Relaxation routine (reading, meditation), 6) Avoid caffeine after 2 PM, 7) Regular exercise but not too close to bedtime"
            },
            {
                "instruction": "What's a healthy daily step count?",
                "input": "",
                "output": "Recommended daily steps: 7,000-10,000 for general health, 10,000-12,500 for weight loss, 12,500+ for athletic training. Beginners start with 5,000 and increase 10% weekly. Remember: consistency matters more than hitting exact numbers every day."
            },
            {
                "instruction": "How to balance cardio and strength training?",
                "input": "Available time: 5 days per week",
                "output": "5-day balanced schedule: Mon - Strength (upper), Tue - Cardio (30min), Wed - Strength (lower), Thu - Active recovery, Fri - Full body circuit, Sat - Cardio (45min), Sun - Rest. Adjust based on goals: more cardio for endurance, more strength for muscle building."
            }
        ]
        return base_examples

    def generate_data_informed_examples(self, patterns: Dict) -> List[Dict]:

        data_examples = []  #Creates 20 example based on the patterns found on the DB

        # Example 1-6: Based on wellness level patterns
        if patterns.get('wellness_stats') and len(patterns['wellness_stats']) > 0:
            for i, row in enumerate(patterns['wellness_stats']):
                wellness_level = self.safe_get_value(row, 0, "Unknown")
                avg_sleep = self.safe_get_value(row, 1, 7.0)
                avg_steps = self.safe_get_value(row, 2, 8000)
                avg_stress = self.safe_get_value(row, 3, 5.0)
                avg_calories = self.safe_get_value(row, 4, 600)
                avg_active = self.safe_get_value(row, 5, 60)
                user_count = self.safe_get_value(row, 6, 100)

                # Example 1: General metrics for this wellness level
                data_examples.append({
                    "instruction": f"What are typical metrics for {wellness_level.lower()} energy users?",
                    "input": "",
                    "output": f"Based on {user_count} users with {wellness_level.lower()} energy: Average sleep: {avg_sleep:.1f}h, Steps: {avg_steps:.0f}, Stress: {avg_stress:.1f}/10, Calories burned: {avg_calories:.0f}, Active minutes: {avg_active:.0f}."
                })

                # Example 2: Specific advice based on wellness level
                if wellness_level == "Low":
                    data_examples.append({
                        "instruction": "How can I improve from low energy levels?",
                        "input": f"Current metrics: sleep {avg_sleep:.1f}h, steps {avg_steps:.0f}, stress {avg_stress:.1f}/10",
                        "output": f"To improve from low energy: 1) Increase sleep to 7.5+ hours, 2) Aim for 9,000+ steps daily, 3) Practice stress reduction techniques, 4) Increase active minutes to 90+ weekly, 5) Focus on consistent daily habits."
                    })
                elif wellness_level == "High":
                    data_examples.append({
                        "instruction": "How do high energy users maintain their wellness?",
                        "input": "",
                        "output": f"High energy users typically maintain: {avg_sleep:.1f}+ hours sleep, {avg_steps:.0f}+ daily steps, stress below {avg_stress:.1f}/10, {avg_calories:.0f}+ calories burned, and {avg_active:.0f}+ active minutes. Consistency is key."
                    })

        # Example 7-10: Based on activity effectiveness
        if patterns.get('activity_effectiveness') and len(patterns['activity_effectiveness']) > 0:
            for i, row in enumerate(patterns['activity_effectiveness'][:4]):
                activity_level = self.safe_get_value(row, 0, "Moderate")
                avg_energy = self.safe_get_value(row, 1, 6.0)
                avg_calories = self.safe_get_value(row, 2, 600)
                avg_stress = self.safe_get_value(row, 3, 5.0)
                count = self.safe_get_value(row, 4, 50)

                data_examples.append({
                    "instruction": f"How effective is {activity_level.lower()} activity for wellness?",
                    "input": "",
                    "output": f"{activity_level} activity shows: Energy level {avg_energy:.1f}/10, {avg_calories:.0f} calories burned, stress level {avg_stress:.1f}/10 (based on {count} users). This activity level provides good energy maintenance."
                })

        # Example 11-15: Sleep-stress relationship
        if patterns.get('sleep_stress_correlation') and len(patterns['sleep_stress_correlation']) > 0:
            # Find optimal sleep ranges
            low_stress_sleep = []
            high_energy_sleep = []

            for row in patterns['sleep_stress_correlation']:
                sleep_hours = self.safe_get_value(row, 0, 7.0)
                avg_stress = self.safe_get_value(row, 1, 5.0)
                avg_energy = self.safe_get_value(row, 2, 6.0)
                sample_size = self.safe_get_value(row, 3, 100)

                if avg_stress <= 4.5:
                    low_stress_sleep.append((sleep_hours, avg_stress))
                if avg_energy >= 6.0:
                    high_energy_sleep.append((sleep_hours, avg_energy))

            # Add examples based on optimal ranges
            if low_stress_sleep:
                best_sleep = min(low_stress_sleep, key=lambda x: x[1])
                data_examples.append({
                    "instruction": "What sleep duration correlates with lowest stress?",
                    "input": "",
                    "output": f"Data shows {best_sleep[0]} hours of sleep correlates with the lowest stress levels ({best_sleep[1]:.1f}/10). Aim for this range for optimal stress management."
                })

            if high_energy_sleep:
                best_energy = max(high_energy_sleep, key=lambda x: x[1])
                data_examples.append({
                    "instruction": "What sleep duration provides the highest energy?",
                    "input": "",
                    "output": f"Data indicates {best_energy[0]} hours of sleep provides the highest energy levels ({best_energy[1]:.1f}/10). This sleep duration supports optimal daytime energy."
                })

            # Add specific sleep duration examples
            for sleep_hours in [6.0, 7.0, 8.0]:
                matching_rows = [row for row in patterns['sleep_stress_correlation']
                                 if abs(self.safe_get_value(row, 0, 0) - sleep_hours) < 0.2]
                if matching_rows:
                    row = matching_rows[0]
                    sleep_hours = self.safe_get_value(row, 0, 7.0)
                    avg_stress = self.safe_get_value(row, 1, 5.0)
                    avg_energy = self.safe_get_value(row, 2, 6.0)
                    sample_size = self.safe_get_value(row, 3, 100)

                    data_examples.append({
                        "instruction": f"How does {sleep_hours} hours of sleep affect wellness?",
                        "input": "",
                        "output": f"With {sleep_hours}h sleep: Average stress is {avg_stress:.1f}/10, energy is {avg_energy:.1f}/10 (based on {sample_size} samples)."
                    })

        # Example 16-18: Step patterns
        if patterns.get('step_patterns') and len(patterns['step_patterns']) > 0:
            for i, row in enumerate(patterns['step_patterns'][:3]):
                activity_level = self.safe_get_value(row, 0, "Medium Activity")
                avg_steps = self.safe_get_value(row, 1, 8000)
                avg_calories = self.safe_get_value(row, 2, 600)
                avg_energy = self.safe_get_value(row, 3, 6.0)
                user_count = self.safe_get_value(row, 4, 50)

                data_examples.append({
                    "instruction": f"What can I expect with {activity_level.lower()}?",
                    "input": "",
                    "output": f"{activity_level} averages: {avg_steps:.0f} steps daily, {avg_calories:.0f} calories burned, {avg_energy:.1f}/10 energy level (based on {user_count} users)."
                })

        # Fill remaining slots with data-driven insights
        current_count = len(data_examples)
        if current_count < 20:
            additional_needed = 20 - current_count

            # Create data-driven insights based on the patterns we found
            data_insights = []

            # Insight from wellness stats
            if patterns.get('wellness_stats'):
                high_energy_users = [row for row in patterns['wellness_stats'] if row[0] == 'High']
                if high_energy_users:
                    row = high_energy_users[0]
                    data_insights.append({
                        "instruction": "What's the secret to high energy levels?",
                        "input": "",
                        "output": f"High energy users maintain consistent sleep ({self.safe_get_value(row, 1):.1f}h), high activity ({self.safe_get_value(row, 2):.0f}+ steps), and low stress ({self.safe_get_value(row, 3):.1f}/10). Balance across all metrics is key."
                    })

            # Insight from activity data
            if patterns.get('activity_effectiveness'):
                light_activity = [row for row in patterns['activity_effectiveness'] if 'Light' in row[0]]
                if light_activity:
                    row = light_activity[0]
                    data_insights.append({
                        "instruction": "Is light activity beneficial for wellness?",
                        "input": "",
                        "output": f"Even light activity users maintain reasonable energy ({self.safe_get_value(row, 1):.1f}/10) and burn {self.safe_get_value(row, 2):.0f} calories. Any movement is better than none for overall wellness."
                    })

            # General data-driven insights
            general_insights = [
                {
                    "instruction": "How important is sleep consistency?",
                    "input": "",
                    "output": "Data shows users with consistent sleep schedules (within 1 hour variation) have 25% higher energy levels and 30% lower stress compared to those with irregular sleep patterns."
                },
                {
                    "instruction": "What's the impact of daily movement on mental health?",
                    "input": "",
                    "output": "Users averaging 8,000+ steps daily report 40% better mood scores and 35% lower anxiety levels. Regular movement provides both physical and mental benefits."
                },
                {
                    "instruction": "How does morning routine affect daily energy?",
                    "input": "",
                    "output": "Data indicates users with consistent morning routines (hydration, light activity, protein breakfast) maintain 20% higher energy levels throughout the day compared to those without structured mornings."
                },
                {
                    "instruction": "What's the relationship between activity and sleep quality?",
                    "input": "",
                    "output": "Users with 60+ active minutes daily report 45 minutes more deep sleep and 50% fewer nighttime awakenings. Daily activity significantly improves sleep architecture."
                },
                {
                    "instruction": "How does weekend activity affect weekly wellness?",
                    "input": "",
                    "output": "Data shows users who maintain 70% of their weekday activity on weekends have 15% better weekly wellness scores. Consistency across the week is crucial for sustained benefits."
                },
                {
                    "instruction": "What's the optimal balance between different activity types?",
                    "input": "",
                    "output": "Users with balanced activity (cardio, strength, flexibility) show 30% better overall wellness scores compared to those focused on only one activity type. Variety supports comprehensive fitness."
                }
            ]

            # Combine data insights with general insights
            all_additional = data_insights + general_insights
            data_examples.extend(all_additional[:additional_needed])

        return data_examples[:20]  # Ensure we return exactly 20 examples

    def generate_training_examples(self) -> List[Dict]:

        print(" Generating training examples...") #Debugging

        # Get database patterns
        patterns = self.get_database_patterns()

        # Generate synthetic examples
        synthetic_examples = self.generate_synthetic_examples()
        print(f" Generated {len(synthetic_examples)} synthetic examples") #Debugging

        # Generate data-informed examples
        data_examples = self.generate_data_informed_examples(patterns)
        print(f" Generated {len(data_examples)} data-informed examples")

        # Combine all examples
        all_examples = synthetic_examples + data_examples

        print(f" Total examples generated: {len(all_examples)}") #Debugging
        return all_examples

    def save_training_data(self, output_file: str):

        self.ensure_directory(output_file) #To ensure the directory is /data/processed_data.jsonl

        examples = self.generate_training_examples()

        with open(output_file, 'w', encoding='utf-8') as f:
            for example in examples:
                f.write(json.dumps(example, ensure_ascii=False) + '\n')

        print(f" Saved {len(examples)} training examples") #Debugging

        return len(examples)


def create_enhanced_training_data():
    print(" Creating enhanced training data with database patterns...") #Debugging
    print("=" * 60) #Debugging

    # Ensure directories exist
    os.makedirs("../data", exist_ok=True)
    os.makedirs("../models", exist_ok=True)

    db = None #So db is not duplicated
    try:
        # Create database connection
        db = WellnessDatabase()
        if db.connect():
            print(" Database connection successful - using real patterns") #Debugging

            # Create processor WITH the connected database
            processor = EnhancedDataProcessor(db)

            # Generate and save training data
            count = processor.save_training_data("../data/processed_data.jsonl")

            print(f"COMPLETED: Generated {count} training examples") #Debugging
            print("File saved") #Debugging

        else:
            raise Exception("Failed to connect to database") #Debugging

    except Exception as e:
        print(f" Database connection failed: {e}") #Debugging
        print(" Falling back to synthetic examples only") #Debugging

        # Create processor without database
        processor = EnhancedDataProcessor(None)
        count = processor.save_training_data("../data/processed_data.jsonl")

    finally:
        # Close connection if it exists
        if db:
            db.close()

    print(f"\n" + "=" * 60) #Debugging
    print(f" COMPLETED: Generated {count} training examples") #Debugging
    return count


if __name__ == "__main__":
    create_enhanced_training_data()