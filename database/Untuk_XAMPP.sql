-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3307
-- Generation Time: Jan 31, 2026 at 07:34 AM
-- Server version: 8.0.30
-- PHP Version: 8.3.26

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `keuangan_pribadi_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `budget`
--

CREATE TABLE `budget` (
  `id` int NOT NULL,
  `kategori_id` int NOT NULL,
  `nominal_max` decimal(15,2) NOT NULL,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `budget`
--

INSERT INTO `budget` (`id`, `kategori_id`, `nominal_max`, `updated_at`) VALUES
(1, 5, 2000000.00, '2026-01-30 06:27:45'),
(2, 3, 3000000.00, '2026-01-30 06:28:00'),
(3, 4, 5000000.00, '2026-01-30 06:28:08'),
(4, 6, 4000000.00, '2026-01-30 06:36:18'),
(5, 7, 2500000.00, '2026-01-30 06:36:18'),
(6, 8, 1000000.00, '2026-01-30 06:36:18'),
(7, 9, 800000.00, '2026-01-30 06:36:18');

-- --------------------------------------------------------

--
-- Table structure for table `debts`
--

CREATE TABLE `debts` (
  `id` int NOT NULL,
  `nama` varchar(100) NOT NULL,
  `tipe` enum('hutang','piutang') NOT NULL,
  `jumlah` decimal(15,2) NOT NULL,
  `keterangan` text,
  `jatuh_tempo` date DEFAULT NULL,
  `status` enum('belum','lunas') DEFAULT 'belum',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `dibayar` decimal(15,2) DEFAULT '0.00'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `debts`
--

INSERT INTO `debts` (`id`, `nama`, `tipe`, `jumlah`, `keterangan`, `jatuh_tempo`, `status`, `created_at`, `dibayar`) VALUES
(1, 'Andi Saputra', 'hutang', 2500000.00, 'Pinjam untuk kebutuhan darurat', '2026-02-15', 'lunas', '2026-01-30 08:51:20', 0.00),
(2, 'PT Sumber Rezeki', 'piutang', 5000000.00, 'Pembayaran proyek website', '2026-02-10', 'belum', '2026-01-30 08:51:20', 2000000.00),
(3, 'Budi Santoso', 'hutang', 1500000.00, 'Pinjam uang beli laptop', '2026-03-01', 'belum', '2026-01-30 08:51:20', 200000.00),
(4, 'Rina Maharani', 'piutang', 750000.00, 'Pinjaman sementara', '2026-02-05', 'lunas', '2026-01-30 08:51:20', 0.00),
(5, 'Koperasi Kantor', 'hutang', 10000000.00, 'Cicilan koperasi 3 bulan', '2026-04-01', 'belum', '2026-01-30 08:51:20', 3500000.00),
(6, 'CV Digital Kreatif', 'piutang', 3000000.00, 'Jasa desain UI/UX', '2026-02-20', 'belum', '2026-01-30 08:51:20', 1000000.00),
(7, 'Dimas Pratama', 'hutang', 500000.00, 'Pinjam uang makan', '2026-01-30', 'lunas', '2026-01-30 08:51:20', 0.00);

-- --------------------------------------------------------

--
-- Table structure for table `goals`
--

CREATE TABLE `goals` (
  `id` int NOT NULL,
  `nama_tujuan` varchar(100) NOT NULL,
  `target_rupiah` decimal(15,2) NOT NULL,
  `terkumpul` decimal(15,2) DEFAULT '0.00',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `goals`
--

INSERT INTO `goals` (`id`, `nama_tujuan`, `target_rupiah`, `terkumpul`, `created_at`) VALUES
(2, 'Liburan ke Jepang', 25000000.00, 8500000.00, '2026-01-30 07:22:37'),
(3, 'Beli Laptop Baru', 15000000.00, 5000000.00, '2026-01-30 07:22:37'),
(4, 'Dana Darurat', 30000000.00, 12000000.00, '2026-01-30 07:22:37'),
(5, 'Renovasi Kamar', 10000000.00, 3500000.00, '2026-01-30 07:22:37'),
(6, 'Beli Motor', 22000000.00, 10000000.00, '2026-01-30 07:22:37'),
(7, 'Tabungan Nikah', 50000000.00, 17500000.00, '2026-01-30 07:22:37'),
(8, 'Beli iPhone', 18000000.00, 6000000.00, '2026-01-30 07:22:37'),
(9, 'Investasi Saham', 40000000.00, 22000000.00, '2026-01-30 07:22:37'),
(10, 'Umroh Orang Tua', 60000000.00, 25000000.00, '2026-01-30 07:22:37'),
(11, 'Beli Kamera Mirrorless', 20000000.00, 7000000.00, '2026-01-30 07:22:37');

-- --------------------------------------------------------

--
-- Table structure for table `kategori`
--

CREATE TABLE `kategori` (
  `id` int NOT NULL,
  `nama_kategori` varchar(100) NOT NULL,
  `tipe` enum('pemasukan','pengeluaran') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `kategori`
--

INSERT INTO `kategori` (`id`, `nama_kategori`, `tipe`) VALUES
(1, 'Gaji', 'pemasukan'),
(2, 'Bonus', 'pemasukan'),
(3, 'Makan & Minum', 'pengeluaran'),
(4, 'Transportasi', 'pengeluaran'),
(5, 'Hiburan', 'pengeluaran'),
(6, 'Investasi', 'pengeluaran'),
(7, 'Belanja Bulanan', 'pengeluaran'),
(8, 'Tagihan Listrik', 'pengeluaran'),
(9, 'Tagihan Internet', 'pengeluaran'),
(10, 'Freelance', 'pemasukan'),
(11, 'THR', 'pemasukan'),
(12, 'Jual Barang', 'pemasukan');

-- --------------------------------------------------------

--
-- Table structure for table `subscriptions`
--

CREATE TABLE `subscriptions` (
  `id` int NOT NULL,
  `nama_layanan` varchar(100) NOT NULL,
  `biaya` decimal(15,2) NOT NULL,
  `siklus` enum('bulanan','tahunan') DEFAULT 'bulanan',
  `tanggal_tagihan` int NOT NULL,
  `keterangan` text,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `subscriptions`
--

INSERT INTO `subscriptions` (`id`, `nama_layanan`, `biaya`, `siklus`, `tanggal_tagihan`, `keterangan`, `created_at`) VALUES
(1, 'Netflix', 186000.00, 'bulanan', 5, 'Paket Premium 4K', '2026-01-31 06:28:50'),
(2, 'Spotify', 54990.00, 'bulanan', 12, 'Paket Individual', '2026-01-31 06:28:50'),
(3, 'Disney+ Hotstar', 799000.00, 'tahunan', 20, 'Langganan tahunan hemat', '2026-01-31 06:28:50'),
(4, 'YouTube Premium', 99000.00, 'bulanan', 8, 'Bebas iklan & YouTube Music', '2026-01-31 06:28:50'),
(5, 'Canva Pro', 950000.00, 'tahunan', 15, 'Untuk desain dan konten sosial media', '2026-01-31 06:28:50'),
(6, 'Google One 100GB', 26900.00, 'bulanan', 3, 'Penyimpanan cloud tambahan', '2026-01-31 06:28:50'),
(7, 'iCloud+ 200GB', 45000.00, 'bulanan', 18, 'Backup perangkat Apple', '2026-01-31 06:28:50'),
(8, 'ChatGPT Plus', 300000.00, 'bulanan', 10, 'Akses fitur premium AI', '2026-01-31 06:28:50'),
(9, 'Adobe Creative Cloud', 1200000.00, 'tahunan', 25, 'Paket semua aplikasi Adobe', '2026-01-31 06:28:50'),
(10, 'Zoom Pro', 230000.00, 'bulanan', 7, 'Meeting tanpa batas waktu', '2026-01-31 06:28:50'),
(11, 'Microsoft 365', 1199000.00, 'tahunan', 22, 'Word, Excel, PowerPoint resmi', '2026-01-31 06:28:50'),
(12, 'Vidio Platinum', 59000.00, 'bulanan', 14, 'Streaming olahraga & film', '2026-01-31 06:28:50'),
(13, 'Amazon Prime Video', 79000.00, 'bulanan', 9, 'Streaming film & series', '2026-01-31 06:28:50'),
(14, 'HBO Go', 699000.00, 'tahunan', 27, 'Langganan tahunan promo', '2026-01-31 06:28:50'),
(15, 'GitHub Copilot', 100000.00, 'bulanan', 6, 'AI coding assistant', '2026-01-31 06:28:50'),
(16, 'Domain .com', 180000.00, 'tahunan', 30, 'Perpanjangan domain website', '2026-01-31 06:28:50'),
(17, 'Hosting Shared', 1500000.00, 'tahunan', 1, 'Hosting website pribadi', '2026-01-31 06:28:50'),
(18, 'Alight Motion Pro', 45000.00, 'bulanan', 17, 'Editing video tanpa watermark', '2026-01-31 06:28:50');

-- --------------------------------------------------------

--
-- Table structure for table `transaksi`
--

CREATE TABLE `transaksi` (
  `id` int NOT NULL,
  `tanggal` date NOT NULL,
  `jumlah` decimal(15,2) NOT NULL,
  `keterangan` text,
  `kategori_id` int DEFAULT NULL,
  `tipe` enum('pemasukan','pengeluaran') NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transaksi`
--

INSERT INTO `transaksi` (`id`, `tanggal`, `jumlah`, `keterangan`, `kategori_id`, `tipe`, `created_at`) VALUES
(1, '2026-01-29', 50000000.00, 'Bos telah gaji saya ', 1, 'pemasukan', '2026-01-30 02:06:58'),
(2, '2026-01-30', 50000.00, 'Beli makan di restaurant', 3, 'pengeluaran', '2026-01-30 02:07:47'),
(3, '2026-01-01', 50000000.00, 'Gaji Januari', 1, 'pemasukan', '2026-01-30 06:36:31'),
(4, '2026-01-03', 750000.00, 'Belanja bulanan Alfamart', 7, 'pengeluaran', '2026-01-30 06:36:31'),
(5, '2026-01-04', 150000.00, 'Bayar listrik', 8, 'pengeluaran', '2026-01-30 06:36:31'),
(6, '2026-01-05', 200000.00, 'Bayar internet', 9, 'pengeluaran', '2026-01-30 06:36:31'),
(7, '2026-01-06', 300000.00, 'Nonton bioskop', 5, 'pengeluaran', '2026-01-30 06:36:31'),
(8, '2026-01-07', 2000000.00, 'Project freelance web', 10, 'pemasukan', '2026-01-30 06:36:31'),
(9, '2026-01-08', 500000.00, 'Makan & nongkrong', 3, 'pengeluaran', '2026-01-30 06:36:31'),
(10, '2026-01-09', 1000000.00, 'Investasi saham', 6, 'pengeluaran', '2026-01-30 06:36:31'),
(11, '2026-01-10', 250000.00, 'Bensin motor', 4, 'pengeluaran', '2026-01-30 06:36:31'),
(12, '2026-01-11', 3000000.00, 'Bonus perusahaan', 2, 'pemasukan', '2026-01-30 06:36:31'),
(13, '2026-01-12', 100000.00, 'Ngopi cantik', 3, 'pengeluaran', '2026-01-30 06:36:31'),
(14, '2026-01-13', 700000.00, 'Belanja Shopee', 7, 'pengeluaran', '2026-01-30 06:36:31'),
(15, '2026-01-14', 500000.00, 'Jual HP lama', 12, 'pemasukan', '2026-01-30 06:36:31'),
(16, '2026-01-15', 120000.00, 'Makan siang', 3, 'pengeluaran', '2026-01-30 06:36:31'),
(17, '2026-01-16', 800000.00, 'Bayar listrik', 8, 'pengeluaran', '2026-01-30 06:36:31'),
(18, '2026-01-17', 150000.00, 'Parkir & tol', 4, 'pengeluaran', '2026-01-30 06:36:31'),
(19, '2026-01-18', 10000000.00, 'THR', 11, 'pemasukan', '2026-01-30 06:36:31'),
(20, '2026-01-19', 400000.00, 'Hiburan karaoke', 5, 'pengeluaran', '2026-01-30 06:36:31'),
(21, '2026-01-20', 500000.00, 'Freelance desain', 10, 'pemasukan', '2026-01-30 06:36:31'),
(22, '2026-01-21', 200000.00, 'Internet bulanan', 9, 'pengeluaran', '2026-01-30 06:36:31'),
(23, '2026-01-22', 350000.00, 'Belanja bulanan', 7, 'pengeluaran', '2026-01-30 06:36:31'),
(24, '2026-01-23', 180000.00, 'Makan malam', 3, 'pengeluaran', '2026-01-30 06:36:31'),
(25, '2026-01-24', 250000.00, 'Transportasi grab', 4, 'pengeluaran', '2026-01-30 06:36:31'),
(26, '2026-01-25', 600000.00, 'Investasi crypto', 6, 'pengeluaran', '2026-01-30 06:36:31'),
(27, '2026-01-26', 1500000.00, 'Freelance UI/UX', 10, 'pemasukan', '2026-01-30 06:36:31'),
(28, '2026-01-27', 120000.00, 'Ngemil', 3, 'pengeluaran', '2026-01-30 06:36:31'),
(29, '2026-01-28', 400000.00, 'Belanja bulanan', 7, 'pengeluaran', '2026-01-30 06:36:31'),
(30, '2026-01-29', 200000.00, 'Hiburan game', 5, 'pengeluaran', '2026-01-30 06:36:31'),
(31, '2026-01-30', 50000000.00, 'Gaji Februari', 1, 'pemasukan', '2026-01-30 06:36:31');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `profile_pic` varchar(255) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `profile_pic`) VALUES
(2, 'Sanjaya', 'scrypt:32768:8:1$MUonTd3wb5MPU403$307bef5de7d95714a3514c6b4222a705fb6227ab5cc9e56f1745e416731911484838d170028c61dcf7004ef312f5f5fd4557fc05360b7478778c862537c8b229', 'user_2.jpg');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `budget`
--
ALTER TABLE `budget`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_kategori` (`kategori_id`);

--
-- Indexes for table `debts`
--
ALTER TABLE `debts`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `goals`
--
ALTER TABLE `goals`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `kategori`
--
ALTER TABLE `kategori`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `subscriptions`
--
ALTER TABLE `subscriptions`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD PRIMARY KEY (`id`),
  ADD KEY `kategori_id` (`kategori_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `budget`
--
ALTER TABLE `budget`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `debts`
--
ALTER TABLE `debts`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=8;

--
-- AUTO_INCREMENT for table `goals`
--
ALTER TABLE `goals`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=12;

--
-- AUTO_INCREMENT for table `kategori`
--
ALTER TABLE `kategori`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT for table `subscriptions`
--
ALTER TABLE `subscriptions`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- AUTO_INCREMENT for table `transaksi`
--
ALTER TABLE `transaksi`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=60;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `budget`
--
ALTER TABLE `budget`
  ADD CONSTRAINT `budget_ibfk_1` FOREIGN KEY (`kategori_id`) REFERENCES `kategori` (`id`) ON DELETE CASCADE;

--
-- Constraints for table `transaksi`
--
ALTER TABLE `transaksi`
  ADD CONSTRAINT `transaksi_ibfk_1` FOREIGN KEY (`kategori_id`) REFERENCES `kategori` (`id`) ON DELETE SET NULL;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
