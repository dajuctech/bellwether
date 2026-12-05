"""The Bellwether pipeline, split into one small module per step.

Read the steps in this order:
  data_sources     get the data (prices + economy)
  build_dataframe  one combined table
  features         build the features and target
  model            train + tune
  predict          turn the model into buy/skip calls
  simulate         backtest and count the money
"""
