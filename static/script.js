document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const loader = submitBtn.querySelector('.loader');
    
    // States
    const initialState = document.getElementById('initial-state');
    const loadingState = document.getElementById('loading-state');
    const resultState = document.getElementById('result-state');
    
    // Result elements
    const gradeBadge = document.getElementById('grade-badge');
    const gradeText = document.getElementById('predicted-grade');
    const featureGraph = document.getElementById('feature-graph');
    // const scatterGraph = document.getElementById('scatter-graph'); // Uncomment to show second graph
    const resetBtn = document.getElementById('reset-btn');

    // UI State Management
    function switchState(targetState) {
        [initialState, loadingState, resultState].forEach(state => {
            state.classList.remove('active');
            setTimeout(() => {
                if(!state.classList.contains('active')) {
                    state.classList.add('hidden');
                }
            }, 400); // Wait for fade out
        });
        
        targetState.classList.remove('hidden');
        // Small timeout to allow display:block to apply before adding opacity
        setTimeout(() => {
            targetState.classList.add('active');
        }, 50);
    }

    // Set styling based on predicted grade
    function setGradeStyling(grade) {
        gradeText.innerText = grade;
        
        let color, bg, border;
        
        if (grade === 'High') {
            color = 'var(--success)';
            bg = 'rgba(16, 185, 129, 0.1)';
            border = 'rgba(16, 185, 129, 0.3)';
            gradeBadge.style.boxShadow = '0 0 20px rgba(16, 185, 129, 0.15)';
        } else if (grade === 'Medium') {
            color = 'var(--warning)';
            bg = 'rgba(245, 158, 11, 0.1)';
            border = 'rgba(245, 158, 11, 0.3)';
            gradeBadge.style.boxShadow = '0 0 20px rgba(245, 158, 11, 0.15)';
        } else {
            color = 'var(--danger)';
            bg = 'rgba(239, 68, 68, 0.1)';
            border = 'rgba(239, 68, 68, 0.3)';
            gradeBadge.style.boxShadow = '0 0 20px rgba(239, 68, 68, 0.15)';
        }
        
        gradeBadge.style.color = color;
        gradeBadge.style.backgroundColor = bg;
        gradeBadge.style.borderColor = border;
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Button loading UI
        btnText.classList.add('hidden');
        loader.classList.remove('hidden');
        submitBtn.disabled = true;
        
        // Switch to analyzing view
        switchState(loadingState);

        // Collect data
        const formData = new FormData(form);
        const data = {
            study_hours: formData.get('study_hours'),
            sleep_hours: formData.get('sleep_hours'),
            attendance: formData.get('attendance'),
            phone_usage: formData.get('phone_usage'),
            assignment: formData.get('assignment')
        };

        try {
            // Simulated delay for premium analytical effect (1.5s)
            await new Promise(r => setTimeout(r, 1500));
            
            // API Call
            const response = await fetch('/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            });
            
            const result = await response.json();
            
            if (response.ok && result.success) {
                // Update Results UI
                setGradeStyling(result.prediction);
                
                // Add timestamp to bypass browser cache for new graphs
                const timestamp = new Date().getTime();
                
                // Update Graphs
                featureGraph.style.opacity = 0;
                featureGraph.src = result.graphs[0] + "?t=" + timestamp;
                
                // If showing second graph:
                // scatterGraph.style.opacity = 0;
                // scatterGraph.src = result.graphs[1] + "?t=" + timestamp;
                
                // Fade in graph when loaded
                featureGraph.onload = () => { featureGraph.style.opacity = 1; };
                // scatterGraph.onload = () => { scatterGraph.style.opacity = 1; };
                
                switchState(resultState);
            } else {
                alert('Error making prediction: ' + (result.error || 'Unknown error'));
                switchState(initialState);
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Server error. Make sure Flask backend is running.');
            switchState(initialState);
        } finally {
            // Restore button UI
            btnText.classList.remove('hidden');
            loader.classList.add('hidden');
            submitBtn.disabled = false;
        }
    });

    resetBtn.addEventListener('click', () => {
        form.reset();
        switchState(initialState);
    });
});
