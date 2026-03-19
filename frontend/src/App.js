import React, { useEffect } from 'react';
import { Provider } from 'react-redux';
import { store } from './store';
import LogInteractionScreen from './pages/LogInteractionScreen';
import './App.css';

function App() {
  return (
    <Provider store={store}>
      <LogInteractionScreen />
    </Provider>
  );
}

export default App;
