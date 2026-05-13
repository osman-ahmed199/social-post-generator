const productInput = document.getElementById('product');
const platformSelect = document.getElementById('platform');
const toneSelect = document.getElementById('tone');
const generateBtn = document.getElementById('generateBtn');
const loading = document.getElementById('loading');
const results = document.getElementById('results');
const copyButtons = document.querySelectorAll('.copy-btn');
const API_URL = 'https://web-production-f7169.up.railway.app/generate';

// Validation
function validateForm() {
    const product = productInput.value.trim();
    const platform = platformSelect.value;
    const tone = toneSelect.value;
    
    if (!product) {
        alert('يرجى إدخال اسم المنتج');
        return false;
    }
    
    if (!platform) {
        alert('يرجى اختيار المنصة');
        return false;
    }
    
    if (!tone) {
        alert('يرجى اختيار النبرة');
        return false;
    }
    
    return true;
}

// Generate posts
async function generatePosts() {
    if (!validateForm()) {
        return;
    }
    
    const product = productInput.value.trim();
    const platform = platformSelect.value;
    const tone = toneSelect.value;
    
    // Show loading
    loading.classList.remove('hidden');
    results.classList.add('hidden');
    generateBtn.disabled = true;
    
    try {API_URL
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                product: product,
                platform: platform,
                tone: tone
            })
        });
        
        if (!response.ok) {
            throw new Error('فشل في الاتصال بالخادم');
        }
        
        const data = await response.json();
        
        // Display results
        if (data.posts && data.posts.length === 3) {
            document.getElementById('post0').textContent = data.posts[0];
            document.getElementById('post1').textContent = data.posts[1];
            document.getElementById('post2').textContent = data.posts[2];
            results.classList.remove('hidden');
        } else {
            alert('حدث خطأ في استلام البيانات');
        }
        
    } catch (error) {
        console.error('Error:', error);
        alert('حدث خطأ في الاتصال بالخادم. يرجى المحاولة مرة أخرى.');
    } finally {
        loading.classList.add('hidden');
        generateBtn.disabled = false;
    }
}

// Copy to clipboard
async function copyToClipboard(index) {
    const postContent = document.getElementById(`post${index}`).textContent;
    
    try {
        await navigator.clipboard.writeText(postContent);
        
        // Show feedback
        const button = document.querySelector(`.copy-btn[data-index="${index}"]`);
        const originalText = button.textContent;
        button.textContent = 'تم النسخ!';
        button.style.background = '#4caf50';
        
        setTimeout(() => {
            button.textContent = originalText;
            button.style.background = '#667eea';
        }, 2000);
        
    } catch (error) {
        console.error('Copy failed:', error);
        alert('فشل في نسخ النص');
    }
}

// Event listeners
generateBtn.addEventListener('click', generatePosts);

copyButtons.forEach(button => {
    button.addEventListener('click', () => {
        const index = button.getAttribute('data-index');
        copyToClipboard(index);
    });
});

// Allow Enter key to submit
productInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        generatePosts();
    }
});
