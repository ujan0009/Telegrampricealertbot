# Overview

This is a Telegram bot application that provides cryptocurrency price monitoring and alerting functionality. The bot allows users to set custom price alerts for various cryptocurrencies and check current prices on demand. It integrates with the CoinGecko API for real-time cryptocurrency data and uses Flask for maintaining uptime on the Replit platform.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Telegram Bot API**: Uses python-telegram-bot library (v20.3) for handling Telegram interactions
- **Command Handlers**: Implements command-based interaction pattern with `/start`, `/setalert`, and `/price` commands
- **Asynchronous Processing**: Uses async/await pattern for handling Telegram updates

## Data Storage
- **In-Memory Storage**: User alerts are stored in a simple dictionary structure (`user_alerts = {chat_id: {symbol: target_price}}`)
- **No Persistent Database**: Current implementation loses data on restart, suitable for simple use cases

## External Data Integration
- **CoinGecko API**: Primary data source for cryptocurrency prices
- **RESTful API Calls**: Uses requests library for HTTP communication
- **Error Handling**: Basic exception handling for API failures

## Hosting Architecture
- **Flask Web Server**: Minimal web server running on port 8080 for Replit uptime monitoring
- **Threading**: Separate thread for Flask server to avoid blocking the bot
- **Keep-Alive Mechanism**: Simple HTTP endpoint to prevent Replit from sleeping

## Communication Flow
- **User Commands**: Bot receives commands via Telegram
- **Price Fetching**: Bot queries CoinGecko API for current prices
- **Alert Management**: Bot stores and manages user-specific price alerts
- **Response Delivery**: Bot sends responses back through Telegram

# External Dependencies

## APIs and Services
- **Telegram Bot API**: Core messaging platform integration
- **CoinGecko API**: Cryptocurrency price data provider (free tier)
- **Replit Hosting**: Cloud hosting platform with uptime requirements

## Python Libraries
- **python-telegram-bot (v20.3)**: Telegram bot framework
- **requests**: HTTP client for API calls
- **flask**: Lightweight web framework for uptime monitoring
- **threading**: Built-in Python library for concurrent execution

## Infrastructure Requirements
- **Internet Connection**: Required for API calls and Telegram communication
- **Persistent Runtime**: Needs continuous execution for alert monitoring (currently incomplete)
- **Port 8080**: Web server port for Replit uptime endpoint