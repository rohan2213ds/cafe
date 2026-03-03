-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Mar 03, 2026 at 04:42 PM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `coffee_shop_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `customers`
--

CREATE TABLE `customers` (
  `id` int(11) NOT NULL,
  `name` varchar(100) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `email` varchar(100) DEFAULT NULL,
  `loyalty_points` int(11) DEFAULT 0,
  `total_spent` decimal(10,2) DEFAULT 0.00,
  `visit_count` int(11) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `customers`
--

INSERT INTO `customers` (`id`, `name`, `phone`, `email`, `loyalty_points`, `total_spent`, `visit_count`, `created_at`) VALUES
(3, 'raj', '8670', 'ssdsd', 0, 0.00, 0, '2026-03-03 13:11:14'),
(4, 'daa', '89877', 'userchat12@gmail.com', 20, 20.00, 1, '2026-03-03 13:15:19'),
(5, 'Rohan Rajbanshi', '98', 'ssdsd', 30, 30.00, 1, '2026-03-03 13:22:37');

-- --------------------------------------------------------

--
-- Table structure for table `inventory`
--

CREATE TABLE `inventory` (
  `id` int(11) NOT NULL,
  `item_name` varchar(100) NOT NULL,
  `category` varchar(50) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `stock_quantity` int(11) NOT NULL DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `image_url` varchar(500) DEFAULT 'https://cdn-icons-png.flaticon.com/512/3054/3054889.png',
  `reorder_level` int(11) DEFAULT 5,
  `rack_location` varchar(50) DEFAULT 'Main Storefront'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `inventory`
--

INSERT INTO `inventory` (`id`, `item_name`, `category`, `price`, `stock_quantity`, `created_at`, `image_url`, `reorder_level`, `rack_location`) VALUES
(5, 'Espresso', 'Beverage', 1.02, 7, '2026-03-02 17:07:43', '/static/uploads/Untitled-1.png', 5, 'Main Storefront'),
(8, 'Capachinoss', 'Beverage', 10.00, 3, '2026-03-02 17:22:02', '/static/uploads/paper-cup-for-coffee-on-a-transparent-background-vector-29602824-removebg-preview.png', 5, 'Main Storefront'),
(9, 'tea', 'Beverage', 10.00, 4, '2026-03-02 17:23:25', '/static/uploads/paper-cup-for-coffee-on-a-transparent-background-vector-29602824-removebg-preview.png', 5, 'Main Storefront'),
(10, 'sdad', 'Pastry', 22.00, 15, '2026-03-03 10:53:12', 'https://cdn-icons-png.flaticon.com/512/3054/3054889.png', 5, 'Main Storefront');

-- --------------------------------------------------------

--
-- Table structure for table `orders`
--

CREATE TABLE `orders` (
  `id` int(11) NOT NULL,
  `cashier_id` int(11) DEFAULT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `order_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `customer_id` int(11) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `orders`
--

INSERT INTO `orders` (`id`, `cashier_id`, `total_amount`, `order_date`, `customer_id`) VALUES
(13, NULL, 2.04, '2026-03-02 17:08:05', NULL),
(14, NULL, 10.00, '2026-03-02 17:26:56', NULL),
(15, NULL, 20.00, '2026-03-03 10:33:21', NULL),
(16, NULL, 50.00, '2026-03-03 10:42:40', NULL),
(17, NULL, 44.00, '2026-03-03 11:55:36', NULL),
(18, NULL, 22.00, '2026-03-03 11:56:38', NULL),
(19, NULL, 22.00, '2026-03-03 12:00:12', NULL),
(23, NULL, 20.00, '2026-03-03 13:15:22', 4),
(24, NULL, 30.00, '2026-03-03 13:22:42', 5);

-- --------------------------------------------------------

--
-- Table structure for table `order_items`
--

CREATE TABLE `order_items` (
  `id` int(11) NOT NULL,
  `order_id` int(11) DEFAULT NULL,
  `inventory_id` int(11) DEFAULT NULL,
  `quantity` int(11) NOT NULL,
  `subtotal` decimal(10,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `order_items`
--

INSERT INTO `order_items` (`id`, `order_id`, `inventory_id`, `quantity`, `subtotal`) VALUES
(15, 13, 5, 2, 2.04),
(16, 14, 8, 1, 10.00),
(17, 15, 8, 2, 20.00),
(18, 16, 9, 5, 50.00),
(19, 17, 10, 2, 44.00),
(20, 18, 10, 1, 22.00),
(21, 19, 10, 1, 22.00),
(25, 23, 9, 2, 20.00),
(26, 24, 8, 3, 30.00);

-- --------------------------------------------------------

--
-- Table structure for table `sales`
--

CREATE TABLE `sales` (
  `id` int(11) NOT NULL,
  `items_summary` text NOT NULL,
  `total_amount` decimal(10,2) NOT NULL,
  `sale_date` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` varchar(20) DEFAULT 'Pending',
  `payment_method` varchar(50) DEFAULT 'Cash'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `sales`
--

INSERT INTO `sales` (`id`, `items_summary`, `total_amount`, `sale_date`, `status`, `payment_method`) VALUES
(1, '1x tea', 10.00, '2026-03-02 18:06:49', 'Completed', 'Cash'),
(2, '1x tea', 10.00, '2026-03-02 18:07:04', 'Completed', 'Cash'),
(3, '4x Capachinoss', 40.00, '2026-03-02 18:07:49', 'Completed', 'Cash'),
(4, '2x Capachinoss', 20.00, '2026-03-03 10:33:21', 'Completed', 'Cash'),
(5, '5x tea', 50.00, '2026-03-03 10:42:40', 'Completed', 'Cash'),
(6, '2x sdad', 44.00, '2026-03-03 11:55:36', 'Completed', 'Cash'),
(7, '1x sdad', 22.00, '2026-03-03 11:56:38', 'Completed', 'Cash'),
(8, '1x sdad', 22.00, '2026-03-03 12:00:12', 'Completed', 'Cash'),
(9, '2x tea', 20.00, '2026-03-03 13:15:22', 'Completed', 'Cash'),
(10, '3x Capachinoss', 30.00, '2026-03-03 13:22:42', 'Completed', 'QR');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('admin','cashier') DEFAULT 'cashier',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `role`, `created_at`) VALUES
(3, 'admin2', 'scrypt:32768:8:1$v4gYYwVjjWhvDmdQ$97fcc559c30135007179bd5911046bf8a64a8abdbd0ea46a667e1c3ef42a0093ba4aa6bd1bd988716e73c3938e8b40e87e0e8b2e3c3d9f39296fef00681620e0', 'cashier', '2026-03-02 17:42:32'),
(4, 'admin', 'scrypt:32768:8:1$0RI6jSrVSb8f0axb$0cef2e8267ad2a09f5a428e050ff1d1277e5651e195e13844741069f05196ba3d6f72c3fdb8d7696de6e4ae98e70a5417e260718db0314f73199026900a1aff6', 'admin', '2026-03-02 18:47:01');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `customers`
--
ALTER TABLE `customers`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `phone` (`phone`);

--
-- Indexes for table `inventory`
--
ALTER TABLE `inventory`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `orders`
--
ALTER TABLE `orders`
  ADD PRIMARY KEY (`id`),
  ADD KEY `cashier_id` (`cashier_id`);

--
-- Indexes for table `order_items`
--
ALTER TABLE `order_items`
  ADD PRIMARY KEY (`id`),
  ADD KEY `order_id` (`order_id`),
  ADD KEY `inventory_id` (`inventory_id`);

--
-- Indexes for table `sales`
--
ALTER TABLE `sales`
  ADD PRIMARY KEY (`id`);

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
-- AUTO_INCREMENT for table `customers`
--
ALTER TABLE `customers`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `inventory`
--
ALTER TABLE `inventory`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `orders`
--
ALTER TABLE `orders`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=25;

--
-- AUTO_INCREMENT for table `order_items`
--
ALTER TABLE `order_items`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=27;

--
-- AUTO_INCREMENT for table `sales`
--
ALTER TABLE `sales`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `orders`
--
ALTER TABLE `orders`
  ADD CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`cashier_id`) REFERENCES `users` (`id`) ON DELETE SET NULL;

--
-- Constraints for table `order_items`
--
ALTER TABLE `order_items`
  ADD CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`inventory_id`) REFERENCES `inventory` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
