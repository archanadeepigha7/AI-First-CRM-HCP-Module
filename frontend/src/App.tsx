import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { RootState } from './store';
import { hideAlert } from './store/slices/uiSlice';
import Header from './components/Header';
import FormPanel from './components/FormPanel';
import ChatPanel from './components/ChatPanel';
import './styles/index.css';
import './styles/layout.css';
import './styles/panels.css';

const App: React.FC = () => {
  const dispatch = useDispatch();
  const alert = useSelector((state: RootState) => state.ui.alert);

  useEffect(() => {
    let timer: number;
    if (alert.type) {
      timer = window.setTimeout(() => {
        dispatch(hideAlert());
      }, 4000);
    }
    return () => {
      if (timer) window.clearTimeout(timer);
    };
  }, [alert, dispatch]);

  return (
    <div className="app-container">
      <Header />
      <main className="main-content">
        <FormPanel />
        <ChatPanel />
      </main>

      {alert.type && (
        <div className={`alert-toast alert-${alert.type}`}>
          <span>{alert.text}</span>
        </div>
      )}
    </div>
  );
};

export default App;
