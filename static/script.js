document.getElementById('recommender-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const userId = document.getElementById('user-id').value;
    const loading = document.getElementById('loading');
    const errorDiv = document.getElementById('error');
    const resultsSection = document.getElementById('results');
    const personalizedList = document.getElementById('personalized-list');
    const popularityList = document.getElementById('popularity-list');
    
    // Reset state
    errorDiv.classList.add('hidden');
    resultsSection.classList.add('hidden');
    loading.classList.remove('hidden');
    
    if (personalizedList) personalizedList.innerHTML = '';
    if (popularityList) popularityList.innerHTML = '';
    
    try {
        const response = await fetch(`/api/recommendations/${userId}`);
        
        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'An error occurred fetching recommendations.');
        }
        
        const data = await response.json();
        
        // Populate personalized recommendations
        data.personalized.forEach(rec => {
            const li = document.createElement('li');
            li.innerHTML = `
                <div class="movie-title">${rec.title}</div>
                <div class="explanation">${rec.explanation}</div>
            `;
            personalizedList.appendChild(li);
        });
        
        // Populate global popularity
        data.popularity_baseline.forEach(title => {
            const li = document.createElement('li');
            li.innerHTML = `<div class="movie-title">${title}</div>`;
            popularityList.appendChild(li);
        });
        
        loading.classList.add('hidden');
        resultsSection.classList.remove('hidden');
        
    } catch (error) {
        loading.classList.add('hidden');
        errorDiv.textContent = error.message;
        errorDiv.classList.remove('hidden');
    }
});
