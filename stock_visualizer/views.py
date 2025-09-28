import yfinance as yf
import plotly.graph_objs as go
from django.shortcuts import render
from datetime import datetime, timedelta
import pandas as pd
from newsapi import NewsApiClient

def stock_visualizer(request):
    print("View called")
    context = {'stock_code': 'AAPL', 'start_date': '1980-01-01', 'end_date': '2025-06-29'}
    plot1_div = plot2_div = plot3_div = pie_chart_div = ""
    analysis_overview = financial_highlights = stock_performance = risk_factors = ""
    try:
        if request.method == 'POST':
            print("POST request received")
            stock_code = request.POST.get('stock_code', 'AAPL')
            start_date = request.POST.get('start_date', '1980-01-01')
            end_date = request.POST.get('end_date', datetime.now().strftime('%Y-%m-%d'))
            action = request.POST.get('action', 'Submit')

            print(f"Stock code: {stock_code}, Start: {start_date}, Action: {action}")
            stock = yf.Ticker(stock_code)
            hist = stock.history(start=start_date, end=end_date)

            if hist.empty:
                print("No data for this stock code or date range")
                context['company_info'] = f"No data available for {stock_code} in the selected range"
            else:
                print("Data fetched")
                # Default: Closing and Opening Price vs Date
                trace1 = go.Scatter(x=hist.index, y=hist['Close'], name='Close', line=dict(color='red'))
                trace2 = go.Scatter(x=hist.index, y=hist['Open'], name='Open', line=dict(color='orange'))
                fig1 = go.Figure(data=[trace1, trace2])
                fig1.update_layout(title='Closing and Opening Price vs Date', xaxis_title='Date', yaxis_title='Price')
                plot1_div = fig1.to_html(full_html=False)

                # Plot 2: Recent Data (filtered by date range)
                trace3 = go.Scatter(x=hist.index, y=hist['Close'], name='Close')
                fig2 = go.Figure(data=[trace3])
                fig2.update_layout(title='Input stock code', xaxis_title='Date', yaxis_title='Price')
                plot2_div = fig2.to_html(full_html=False)

                if action == 'Stock Price':  # Focus on stock price
                    print("Rendering Stock Price")
                    trace1 = go.Scatter(x=hist.index, y=hist['Close'], name='Close', line=dict(color='red'))
                    fig1 = go.Figure(data=[trace1])
                    fig1.update_layout(title='Stock Price vs Date', xaxis_title='Date', yaxis_title='Price')
                    plot1_div = fig1.to_html(full_html=False)
                    plot3_div = ""  # Remove indicators

                elif action == 'Indicators':  # Focus on indicators
                    print("Rendering Indicators")
                    hist['EMA20'] = hist['Close'].ewm(span=20, adjust=False).mean()
                    trace4 = go.Scatter(x=hist.index, y=hist['EMA20'], name='EMA20', line=dict(color='blue'))
                    fig3 = go.Figure(data=[trace3, trace4])
                    fig3.update_layout(title='Close Price with EMA20', xaxis_title='Date', yaxis_title='Price')
                    plot3_div = fig3.to_html(full_html=False)
                else:
                    # Default or Submit action
                    hist['EMA20'] = hist['Close'].ewm(span=20, adjust=False).mean()
                    trace4 = go.Scatter(x=hist.index, y=hist['EMA20'], name='EMA20', line=dict(color='blue'))
                    fig3 = go.Figure(data=[trace3, trace4])
                    fig3.update_layout(title='Exponential Moving Average vs Date', xaxis_title='Date', yaxis_title='Price')
                    plot3_div = fig3.to_html(full_html=False)

                # Generate Analysis Report
                latest_price = hist['Close'][-1] if not hist.empty else 0
                avg_volume = hist['Volume'].mean() if not hist.empty else 0
                price_change = hist['Close'][-1] - hist['Close'][0] if len(hist) > 1 else 0
                analysis_overview = f"{stock_code} is a leading technology company headquartered in the U.S., known for innovative products."
                financial_highlights = f"Latest Price: ${latest_price:.2f}, Average Daily Volume: {avg_volume:,.0f} shares."
                stock_performance = f"Price Change since {start_date}: ${price_change:.2f} ({(price_change/hist['Close'][0]*100 if hist['Close'][0] else 0):.2f}%)."
                risk_factors = "Potential risks include market volatility, supply chain disruptions, and regulatory changes."

                # Generate Pie Chart for Monthly Volume Distribution
                hist['Month'] = hist.index.strftime('%Y-%m')
                monthly_volume = hist.groupby('Month')['Volume'].sum()
                if not monthly_volume.empty:
                    fig_pie = go.Figure(data=[go.Pie(labels=monthly_volume.index, values=monthly_volume.values)])
                    fig_pie.update_layout(title='Monthly Trading Volume Distribution')
                    pie_chart_div = fig_pie.to_html(full_html=False, include_plotlyjs=False)

                context.update({
                    'stock_code': stock_code,
                    'start_date': start_date,
                    'end_date': end_date,
                    'plot1_div': plot1_div,
                    'plot2_div': plot2_div,
                    'plot3_div': plot3_div,
                    'company_info': stock.info.get('longBusinessSummary', 'No data available'),
                    'analysis_overview': analysis_overview,
                    'financial_highlights': financial_highlights,
                    'stock_performance': stock_performance,
                    'risk_factors': risk_factors,
                    'pie_chart_div': pie_chart_div
                })
                # Fetch dummy news headlines
                news_list = get_stock_news(stock_code)
                context['news_data'] = " | ".join(news_list)


                

                print("Context updated")
        else:
            print("GET request")
    except Exception as e:
        print(f"Error: {e}")
    return render(request, 'stock_visualizer/index.html', context)



def get_stock_news(stock_symbol):
    try:
        api = NewsApiClient(api_key='YOUR_NEWSAPI_KEY')  # 🔁 Replace this with your actual API key
        response = api.get_everything(
            q=stock_symbol,
            language='en',
            sort_by='publishedAt',
            page_size=5
        )
        return [article['title'] for article in response['articles']]
    except Exception as e:
        print("News API error:", e)
        return ["News unavailable at the moment."]