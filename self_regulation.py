import streamlit as st
import time

def get_regulation_strategies(stress_level):
    """
    Get recommended self-regulation strategies based on stress level
    
    Args:
        stress_level (int): Current stress level (1-10)
        
    Returns:
        dict: Dictionary of strategy categories and specific techniques
    """
    # Define strategies by category
    breathing_exercises = [
        "Box Breathing",
        "4-7-8 Breathing",
        "Diaphragmatic Breathing",
        "Equal Breathing",
        "Alternate Nostril Breathing"
    ]
    
    quick_techniques = [
        "5-4-3-2-1 Grounding Exercise",
        "Progressive Muscle Relaxation",
        "Body Scan",
        "Hand Massage",
        "Cold Water on Wrists"
    ]
    
    mindfulness_practices = [
        "Mindful Observation",
        "Mindful Listening",
        "Mindful Walking",
        "Body Awareness Meditation",
        "Loving-Kindness Meditation"
    ]
    
    physical_activities = [
        "Desk Stretches",
        "Quick Walk Around the Building",
        "Shoulder and Neck Rolls",
        "Wall Push-ups",
        "Jumping Jacks"
    ]
    
    cognitive_techniques = [
        "Positive Self-Talk",
        "Cognitive Reframing",
        "Gratitude Practice",
        "Values Reflection",
        "Best Possible Self Visualization"
    ]
    
    high_stress_techniques = [
        "STOP Technique",
        "Sensory Grounding",
        "Self-Compassion Practice",
        "Emergency Stress Stop",
        "Emotional Acceptance"
    ]
    
    # Select appropriate strategies based on stress level
    strategies = {}
    
    if stress_level <= 3:
        # Low stress - maintenance and prevention
        strategies["Breathing Exercises"] = breathing_exercises[:3]
        strategies["Mindfulness Practices"] = mindfulness_practices[:3]
        strategies["Cognitive Techniques"] = cognitive_techniques[:3]
        
    elif stress_level <= 6:
        # Moderate stress - active management
        strategies["Breathing Exercises"] = breathing_exercises[:4]
        strategies["Quick Techniques"] = quick_techniques[:4]
        strategies["Physical Activities"] = physical_activities[:4]
        strategies["Mindfulness Practices"] = mindfulness_practices[:3]
        
    else:
        # High stress - immediate intervention
        strategies["Breathing Exercises"] = breathing_exercises
        strategies["Quick Techniques"] = quick_techniques
        strategies["High Stress Techniques"] = high_stress_techniques
        strategies["Physical Activities"] = physical_activities[:3]
        strategies["Cognitive Techniques"] = cognitive_techniques[:2]
    
    return strategies

def display_regulation_tool(category, strategy):
    """
    Display a specific self-regulation tool to the user
    
    Args:
        category (str): Strategy category
        strategy (str): Specific strategy name
    """
    st.subheader(strategy)
    
    # Breathing Exercises
    if strategy == "Box Breathing":
        st.markdown("""
        ### Box Breathing
        
        This technique helps calm your nervous system and improve focus.
        
        **Instructions:**
        1. Sit upright in a comfortable position
        2. Exhale completely through your mouth
        3. Inhale through your nose for a count of 4
        4. Hold your breath for a count of 4
        5. Exhale through your mouth for a count of 4
        6. Hold your breath for a count of 4
        7. Repeat for at least 4 cycles
        """)
        
        # Interactive box breathing guide
        if st.button("Start Interactive Box Breathing"):
            box_breathing_interactive()
            
    elif strategy == "4-7-8 Breathing":
        st.markdown("""
        ### 4-7-8 Breathing
        
        This technique helps reduce anxiety and may help with falling asleep.
        
        **Instructions:**
        1. Sit upright in a comfortable position
        2. Place the tip of your tongue against the ridge behind your upper front teeth
        3. Exhale completely through your mouth making a whoosh sound
        4. Close your mouth and inhale through your nose for a count of 4
        5. Hold your breath for a count of 7
        6. Exhale completely through your mouth for a count of 8
        7. Repeat for at least 4 cycles
        """)
        
        # Interactive 4-7-8 breathing guide
        if st.button("Start Interactive 4-7-8 Breathing"):
            four_seven_eight_interactive()
            
    elif strategy == "Diaphragmatic Breathing":
        st.markdown("""
        ### Diaphragmatic Breathing (Belly Breathing)
        
        This technique helps strengthen your diaphragm and promotes deeper breathing.
        
        **Instructions:**
        1. Lie on your back with knees bent (or sit in a comfortable position)
        2. Place one hand on your upper chest and the other on your abdomen
        3. Breathe in slowly through your nose, feeling your stomach push against your hand
        4. Keep the hand on your chest as still as possible
        5. Exhale through pursed lips, tightening your abdominal muscles
        6. Continue for 3-5 minutes
        """)
        
    elif strategy == "Equal Breathing":
        st.markdown("""
        ### Equal Breathing
        
        This technique helps balance the nervous system and improve focus.
        
        **Instructions:**
        1. Sit in a comfortable position with your back straight
        2. Inhale through your nose for a count of 4
        3. Exhale through your nose for a count of 4
        4. As you become more comfortable, you can increase to 6-8 counts
        5. Continue for 5-10 minutes
        """)
        
    elif strategy == "Alternate Nostril Breathing":
        st.markdown("""
        ### Alternate Nostril Breathing
        
        This technique helps balance the hemispheres of the brain and reduce stress.
        
        **Instructions:**
        1. Sit comfortably with your back straight
        2. Place your left hand on your left knee
        3. Lift your right hand toward your nose
        4. Close your right nostril with your right thumb
        5. Inhale through your left nostril
        6. Close your left nostril with your right ring finger
        7. Open and exhale through your right nostril
        8. Inhale through your right nostril
        9. Close your right nostril with your thumb
        10. Open and exhale through your left nostril
        11. Continue for 5-10 cycles
        """)
    
    # Quick Techniques
    elif strategy == "5-4-3-2-1 Grounding Exercise":
        st.markdown("""
        ### 5-4-3-2-1 Grounding Exercise
        
        This technique helps bring you back to the present moment when feeling anxious or overwhelmed.
        
        **Instructions:**
        
        Acknowledge:
        - 5 things you can see
        - 4 things you can touch/feel
        - 3 things you can hear
        - 2 things you can smell (or like to smell)
        - 1 thing you can taste (or like to taste)
        
        Take your time with each step, really focusing on each sense.
        """)
        
    elif strategy == "Progressive Muscle Relaxation":
        st.markdown("""
        ### Progressive Muscle Relaxation
        
        This technique helps reduce muscle tension and physical stress.
        
        **Instructions:**
        1. Sit or lie in a comfortable position
        2. Take a few deep breaths
        3. For each muscle group, tense for 5 seconds then relax for 10-15 seconds:
            - Feet and toes
            - Calves
            - Thighs
            - Abdomen
            - Chest
            - Hands and arms
            - Shoulders
            - Neck
            - Face
        4. Notice the difference between tension and relaxation
        """)
        
    elif strategy == "Body Scan":
        st.markdown("""
        ### Body Scan
        
        This technique helps increase body awareness and release tension.
        
        **Instructions:**
        1. Lie down or sit in a comfortable position
        2. Close your eyes and take several deep breaths
        3. Bring attention to your feet, noticing any sensations
        4. Slowly move your attention up through your body:
            - Ankles
            - Calves and knees
            - Thighs
            - Hips and pelvis
            - Abdomen
            - Chest
            - Back
            - Hands and arms
            - Shoulders and neck
            - Face and head
        5. Notice sensations without judgment
        6. If you notice tension, intentionally relax that area
        """)
        
    elif strategy == "Hand Massage":
        st.markdown("""
        ### Hand Massage
        
        This quick technique activates pressure points that can help reduce stress.
        
        **Instructions:**
        1. Start by applying lotion or oil if available (optional)
        2. Use your thumb to make small circles in the palm of your opposite hand
        3. Gently squeeze the base of each finger
        4. Pull each finger gently from base to tip
        5. Use your thumb and index finger to massage around your wrist
        6. Repeat with the other hand
        """)
        
    elif strategy == "Cold Water on Wrists":
        st.markdown("""
        ### Cold Water on Wrists
        
        This technique helps activate the vagus nerve and can quickly reduce stress.
        
        **Instructions:**
        1. Go to the nearest sink or water source
        2. Run cold water over your wrists for 30-60 seconds
        3. Alternatively, place a cold, wet paper towel on your wrists
        4. Take slow, deep breaths while doing this
        5. Notice the cooling sensation and how it affects your body
        """)
    
    # Mindfulness Practices
    elif strategy == "Mindful Observation":
        st.markdown("""
        ### Mindful Observation
        
        This practice helps bring your attention to the present moment.
        
        **Instructions:**
        1. Choose a natural object in your environment (e.g., a plant, cloud, or insect)
        2. Focus on watching it for 1-2 minutes
        3. Observe it as if you're seeing it for the first time
        4. Explore its colors, textures, patterns, and forms
        5. Allow yourself to be fully connected to the experience
        """)
        
    elif strategy == "Mindful Listening":
        st.markdown("""
        ### Mindful Listening
        
        This practice helps you become fully present through your sense of hearing.
        
        **Instructions:**
        1. Close your eyes
        2. Pay attention to the sounds around you
        3. Try to identify each different sound
        4. Notice the qualities of each sound: pitch, volume, rhythm
        5. Don't judge the sounds as good or bad, just observe them
        6. If your mind wanders, gently bring it back to listening
        """)
        
    elif strategy == "Mindful Walking":
        st.markdown("""
        ### Mindful Walking
        
        This practice combines light physical activity with mindfulness.
        
        **Instructions:**
        1. Find a quiet place where you can walk for a few minutes
        2. Walk at a natural, comfortable pace
        3. Pay attention to each step and the sensation of your feet touching the ground
        4. Notice the movement of your body as you walk
        5. When your mind wanders, bring your attention back to the physical sensations of walking
        """)
        
    elif strategy == "Body Awareness Meditation":
        st.markdown("""
        ### Body Awareness Meditation
        
        This practice helps you connect with your body in the present moment.
        
        **Instructions:**
        1. Sit or lie in a comfortable position
        2. Close your eyes and take a few deep breaths
        3. Notice the sensations where your body contacts the chair or floor
        4. Scan through your body, noticing sensations without judgment
        5. If you notice tension, breathe into that area
        6. Continue for 5-10 minutes
        """)
        
    elif strategy == "Loving-Kindness Meditation":
        st.markdown("""
        ### Loving-Kindness Meditation
        
        This practice helps cultivate feelings of goodwill toward yourself and others.
        
        **Instructions:**
        1. Sit comfortably with eyes closed
        2. Take a few deep breaths
        3. Bring to mind yourself and repeat silently:
           - "May I be happy"
           - "May I be healthy"
           - "May I be safe"
           - "May I live with ease"
        4. Next, bring to mind a loved one and repeat the same phrases for them
        5. Continue with a neutral person, a difficult person, and finally all beings
        6. Practice for 5-10 minutes
        """)
    
    # Physical Activities
    elif strategy == "Desk Stretches":
        st.markdown("""
        ### Desk Stretches
        
        These stretches can be done at your desk to release tension.
        
        **Instructions:**
        
        **Neck Stretch:**
        1. Gently tilt your right ear toward your right shoulder
        2. Hold for 15-30 seconds
        3. Repeat on the left side
        
        **Shoulder Rolls:**
        1. Roll your shoulders forward 5 times
        2. Roll your shoulders backward 5 times
        
        **Seated Spinal Twist:**
        1. Sit up straight in your chair
        2. Place your right hand on your left knee
        3. Place your left hand behind you on the chair
        4. Gently twist to the left and hold for 15-30 seconds
        5. Repeat on the other side
        
        **Wrist and Finger Stretch:**
        1. Extend your right arm with palm facing forward
        2. Use your left hand to gently pull fingers back
        3. Hold for 15-30 seconds
        4. Repeat on the other side
        """)
        
    elif strategy == "Quick Walk Around the Building":
        st.markdown("""
        ### Quick Walk Around the Building
        
        A short walk can reset your nervous system and provide a mental break.
        
        **Instructions:**
        1. Step away from your classroom or desk
        2. Take a 5-10 minute walk around your building or outside
        3. Focus on your breathing and the sensation of walking
        4. Notice your surroundings using all your senses
        5. Return to work with a refreshed perspective
        """)
        
    elif strategy == "Shoulder and Neck Rolls":
        st.markdown("""
        ### Shoulder and Neck Rolls
        
        These simple movements release tension in areas where teachers often hold stress.
        
        **Instructions:**
        
        **Shoulder Rolls:**
        1. Sit or stand with good posture
        2. Slowly roll both shoulders forward in a circular motion 5 times
        3. Reverse and roll shoulders backward 5 times
        
        **Neck Rolls:**
        1. Gently drop your chin to your chest
        2. Slowly roll your head to the right shoulder
        3. Roll back to center with chin to chest
        4. Roll to the left shoulder
        5. Repeat 3-5 times (avoid rolling head backward)
        """)
        
    elif strategy == "Wall Push-ups":
        st.markdown("""
        ### Wall Push-ups
        
        This exercise helps release tension while providing a quick energy boost.
        
        **Instructions:**
        1. Stand facing a wall, about arm's length away
        2. Place your palms flat against the wall at shoulder height
        3. Bend your elbows to bring your body toward the wall
        4. Push back to the starting position
        5. Repeat 10-15 times
        6. Focus on your breath and the sensations in your muscles
        """)
        
    elif strategy == "Jumping Jacks":
        st.markdown("""
        ### Jumping Jacks
        
        This quick exercise helps release tension and increase blood flow.
        
        **Instructions:**
        1. Stand with feet together and arms at your sides
        2. Jump while spreading your legs and raising your arms above your head
        3. Jump again to return to starting position
        4. Repeat for 30-60 seconds
        5. Modify by stepping out instead of jumping if needed
        
        Note: Find a private space like an empty classroom or office for this exercise.
        """)
    
    # Cognitive Techniques
    elif strategy == "Positive Self-Talk":
        st.markdown("""
        ### Positive Self-Talk
        
        This technique helps reframe negative thoughts into positive ones.
        
        **Instructions:**
        1. Notice negative thoughts like "I can't handle this class"
        2. Challenge these thoughts: "Is this really true? What evidence supports or contradicts this?"
        3. Replace with more realistic or positive statements:
           - "I have managed challenging situations before"
           - "I have strategies to handle this situation"
           - "This is difficult, but I am capable"
        4. Practice consistently to develop a more positive thought pattern
        
        **Sample Positive Teacher Affirmations:**
        - "I make a positive difference in my students' lives"
        - "I am continually growing and learning as an educator"
        - "I can handle challenges with patience and creativity"
        - "My work is meaningful and important"
        - "I am allowed to set boundaries and take care of myself"
        """)
        
    elif strategy == "Cognitive Reframing":
        st.markdown("""
        ### Cognitive Reframing
        
        This technique helps you change your perspective on stressful situations.
        
        **Instructions:**
        1. Identify a stressful situation (e.g., a difficult parent meeting)
        2. Notice your current thoughts about it
        3. Ask yourself:
           - "What's another way to look at this situation?"
           - "What might be an opportunity within this challenge?"
           - "What would I tell a colleague facing this situation?"
        4. Generate alternative perspectives
        5. Choose a more helpful or balanced viewpoint
        
        **Example:**
        - Initial thought: "This parent always complains and makes my job harder."
        - Reframe: "This parent is very invested in their child's education. Their perspective might help me understand their child better."
        """)
        
    elif strategy == "Gratitude Practice":
        st.markdown("""
        ### Gratitude Practice
        
        This practice helps shift focus from stressors to positive aspects of your life.
        
        **Instructions:**
        1. Take a few minutes to reflect on what you're grateful for
        2. Write down 3-5 things you appreciate in your job or life
        3. Be specific and focus on the details
        4. Include small moments of connection with students or colleagues
        5. Practice regularly, ideally daily
        
        **Example Prompts:**
        - "What student interaction made me smile today?"
        - "What went well in my teaching today?"
        - "What support did I receive from colleagues?"
        - "What did I learn today?"
        - "What aspects of my job align with my values?"
        """)
        
    elif strategy == "Values Reflection":
        st.markdown("""
        ### Values Reflection
        
        This practice helps reconnect you with your purpose as an educator.
        
        **Instructions:**
        1. Take a few minutes to reflect on your core values as a teacher
        2. Ask yourself:
           - "Why did I become a teacher?"
           - "What impact do I hope to have on my students?"
           - "What moments in teaching have felt most meaningful?"
        3. Write down how your daily work connects to these values
        4. Identify one small action you can take today that aligns with your values
        
        This practice is especially helpful during challenging periods when you may feel disconnected from your purpose.
        """)
        
    elif strategy == "Best Possible Self Visualization":
        st.markdown("""
        ### Best Possible Self Visualization
        
        This technique helps build optimism and motivation.
        
        **Instructions:**
        1. Close your eyes and take a few deep breaths
        2. Imagine yourself in the future (e.g., end of school year) having accomplished your goals
        3. Visualize specific details:
           - How do you feel?
           - What are your students doing?
           - What is your classroom environment like?
           - What teaching practices are you implementing?
        4. Engage all your senses in this visualization
        5. After the visualization, write down a few key elements
        
        This practice helps remind you of your capabilities and gives you a positive goal to work toward.
        """)
    
    # High Stress Techniques
    elif strategy == "STOP Technique":
        st.markdown("""
        ### STOP Technique
        
        This technique provides a quick way to break the stress cycle during intense moments.
        
        **Instructions:**
        
        **S - Stop**
        - Pause what you're doing
        - Take a step back if possible
        
        **T - Take a breath**
        - Take several deep breaths
        - Focus on the sensation of breathing
        
        **O - Observe**
        - Notice what's happening in your body
        - Notice what you're thinking and feeling
        - Observe the situation objectively
        
        **P - Proceed**
        - Continue with awareness and intention
        - Choose a response rather than reacting
        
        This technique can be done in as little as 30 seconds during a challenging classroom moment.
        """)
        
    elif strategy == "Sensory Grounding":
        st.markdown("""
        ### Sensory Grounding
        
        This technique helps interrupt the stress response by engaging your senses.
        
        **Instructions:**
        
        When feeling overwhelmed, focus intensely on one of your senses:
        
        **Touch:**
        - Run cool water over your hands
        - Hold a piece of ice
        - Feel the texture of your clothing
        
        **Sight:**
        - Count all items of a certain color in your environment
        - Look at a photograph or image that brings you calm
        - Focus on a small object in detail
        
        **Sound:**
        - Listen to a favorite song
        - Focus on background sounds you normally tune out
        - Hum a calming tune
        
        **Smell:**
        - Keep a small bottle of essential oil (lavender, peppermint)
        - Smell hand lotion or hand sanitizer
        - Step outside for fresh air if possible
        
        **Taste:**
        - Sip cold water slowly
        - Eat a mint or small piece of dark chocolate
        - Notice the flavors and sensations
        """)
        
    elif strategy == "Self-Compassion Practice":
        st.markdown("""
        ### Self-Compassion Practice
        
        This practice helps counteract self-criticism during stressful times.
        
        **Instructions:**
        1. Notice your self-critical thoughts
        2. Place your hand on your heart or another soothing touch
        3. Speak to yourself with kindness, as you would to a good friend:
           - "This is a moment of suffering"
           - "Teaching is challenging, and I'm doing my best"
           - "I'm not alone; many teachers face similar struggles"
           - "May I be kind to myself in this difficult moment"
        4. Take a deep breath and continue with self-compassion
        
        Remember that acknowledging your challenges doesn't diminish your effectiveness as a teacher; it makes you more human and relatable.
        """)
        
    elif strategy == "Emergency Stress Stop":
        st.markdown("""
        ### Emergency Stress Stop
        
        This technique is designed for moments when you need immediate stress relief.
        
        **Instructions:**
        1. Excuse yourself briefly if possible (step into hallway, turn to write on board)
        2. Take 3 very deep breaths, extending the exhale
        3. Press your feet firmly into the ground
        4. Clench and release your fists 3 times
        5. Silently repeat a centering phrase:
           - "I am calm and in control"
           - "This will pass"
           - "I can handle this moment"
        6. Splash cold water on your face if possible
        7. Return with renewed composure
        
        This technique combines physiological interventions to quickly shift your nervous system out of fight-or-flight mode.
        """)
        
    elif strategy == "Emotional Acceptance":
        st.markdown("""
        ### Emotional Acceptance
        
        This practice helps you work with difficult emotions rather than fighting them.
        
        **Instructions:**
        1. Notice the emotion you're experiencing (anxiety, frustration, etc.)
        2. Name it specifically: "I am feeling frustrated right now"
        3. Locate where you feel it in your body
        4. Accept its presence without judgment: "It's okay to feel this way"
        5. Remind yourself that emotions are temporary: "This feeling will pass"
        6. Continue breathing while allowing the emotion to be present
        7. Take mindful action while acknowledging the emotion
        
        This practice helps prevent emotions from escalating and allows you to respond more effectively to challenging situations.
        """)

def box_breathing_interactive():
    """
    Interactive box breathing exercise
    """
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### Follow the breath pattern")
        
        # Box breathing animation
        for _ in range(4):  # 4 cycles
            # Inhale
            st.markdown("## Inhale")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.04)  # 4 seconds total
            
            # Hold
            st.markdown("## Hold")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.04)  # 4 seconds total
            
            # Exhale
            st.markdown("## Exhale")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.04)  # 4 seconds total
            
            # Hold
            st.markdown("## Hold")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.04)  # 4 seconds total
        
        st.success("Box breathing complete. How do you feel?")

def four_seven_eight_interactive():
    """
    Interactive 4-7-8 breathing exercise
    """
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### Follow the breath pattern")
        
        for _ in range(4):  # 4 cycles
            # Inhale
            st.markdown("## Inhale through nose")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.04)  # 4 seconds total
            
            # Hold
            st.markdown("## Hold breath")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.07)  # 7 seconds total
            
            # Exhale
            st.markdown("## Exhale through mouth")
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
                time.sleep(0.08)  # 8 seconds total
        
        st.success("4-7-8 breathing complete. How do you feel?")
