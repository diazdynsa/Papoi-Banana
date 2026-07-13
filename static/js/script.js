// static/js/script.js

document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.getElementById('uploadArea');
    const previewContainer = document.getElementById('previewContainer');
    const previewImg = document.getElementById('previewImg');
    const predictBtn = document.getElementById('predictBtn');
    const resultBox = document.getElementById('resultBox');

    // Handle klik pada area dashed border
    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    // Handle klik pada gambar preview untuk ganti gambar (kenyamanan UX)
    previewImg.addEventListener('click', () => {
        fileInput.click();
    });

    // Handle pemilihan gambar
    fileInput.addEventListener('change', function(event) {
        const file = event.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                previewImg.src = e.target.result;
                
                // Menyembunyikan area upload dan memunculkan preview
                uploadArea.style.display = 'none';
                previewContainer.style.display = 'block';
                
                // Mengaktifkan tombol prediksi
                predictBtn.disabled = false;
                
                // Reset hasil prediksi setiap ganti gambar
                resultBox.style.display = 'none';
                resultBox.className = 'result-box mt-4 text-center';
                resultBox.innerHTML = '';
            }
            reader.readAsDataURL(file);
        }
    });

    // Handle klik tombol prediksi
    predictBtn.addEventListener('click', () => {
        if (!fileInput.files[0]) {
            alert("Silakan pilih gambar pisang terlebih dahulu.");
            return;
        }

        const formData = new FormData();
        formData.append("file", fileInput.files[0]);

        // State UI saat memproses
        predictBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Memproses...';
        predictBtn.disabled = true;
        
        resultBox.className = 'result-box mt-4 text-center';
        resultBox.style.display = 'block';
        resultBox.innerHTML = '<i class="fas fa-circle-notch fa-spin me-2"></i>Menganalisis gambar...';
        resultBox.style.color = "#34495e";
        resultBox.style.backgroundColor = "#ecf0f1";
        resultBox.style.borderColor = "transparent";

        // Fetch ke API Flask
        fetch("/predict", {
            method: "POST",
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            // Restore state tombol
            predictBtn.innerHTML = '<i class="fas fa-check-circle me-2"></i>Prediksi Selesai';
            predictBtn.disabled = false;

            // Menampilkan Hasil
            if (data.error) {
                resultBox.innerHTML = '<i class="fas fa-exclamation-triangle me-2"></i>Error: ' + data.error;
                resultBox.className = 'result-box mt-4 text-center result-error';
            } else {
                resultBox.innerHTML = '<i class="fas fa-info-circle me-2"></i>Hasil: <strong>' + data.prediction + '</strong>';
                resultBox.className = 'result-box mt-4 text-center result-success';
            }
        })
        .catch(error => {
            console.error("Error:", error);
            
            // Restore state tombol
            predictBtn.innerHTML = '<i class="fas fa-magic me-2"></i>Papoi';
            predictBtn.disabled = false;
            
            resultBox.innerHTML = '<i class="fas fa-wifi me-2"></i>Terjadi kesalahan koneksi ke server.';
            resultBox.className = 'result-box mt-4 text-center result-error bg-white';
        });
    });
});
