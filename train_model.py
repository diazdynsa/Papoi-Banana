import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping
import os

# Direktori Dataset
train_dir = 'dataset/train'
valid_dir = 'dataset/valid' # Sesuaikan nama folder jika namanya 'val'

# Data Augmentation & Preprocessing
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    fill_mode='nearest'
)

val_datagen = ImageDataGenerator(rescale=1./255)

# Generator Data
train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)

val_generator = val_datagen.flow_from_directory(
    valid_dir,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical'
)

# Simpan nama kelas secara otomatis dari generator
class_names = list(train_generator.class_indices.keys())
print(f"Kelas yang terdeteksi: {class_names}")

# Load model MobileNetV2 (Pre-trained di ImageNet)
base_model = MobileNetV2(weights='imagenet', include_top=False, input_shape=(224, 224, 3))

# Membekukan semua layer di base_model agar tidak dilatih ulang
for layer in base_model.layers:
    layer.trainable = False

# Menambahkan Layer Klasifikasi Baru
x = base_model.output
x = GlobalAveragePooling2D()(x)
x = Dense(128, activation='relu')(x)
x = Dropout(0.5)(x) # Dropout untuk regularisasi
outputs = Dense(train_generator.num_classes, activation='softmax')(x)

model = Model(inputs=base_model.input, outputs=outputs)

# Compile model
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Callback untuk menghentikan training jika val_loss tidak membaik
early_stop = EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

print("Memulai proses training...")
# Melatih Model
epochs = 10
history = model.fit(
    train_generator,
    validation_data=val_generator,
    epochs=epochs,
    callbacks=[early_stop]
)

# Menyimpan model
model.save('model_pisang.h5')
print("Training Selesai! Model berhasil disimpan sebagai 'model_pisang.h5'")

# Menyimpan urutan nama kelas untuk digunakan di app.py
with open("class_names.txt", "w") as f:
    f.write("\n".join(class_names))
