import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [companies, setCompanies] = useState([]);
  const [name, setName] = useState('');
  const [location, setLocation] = useState('');

  useEffect(() => {
    fetchCompanies();
  }, []);

  const fetchCompanies = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/companies/');
      if (!response.ok) {
        throw new Error('Failed to fetch companies');
      }
      const data = await response.json();
      console.log('Fetched companies:', data);
      setCompanies(data);
    } catch (error) {
      console.error('Error fetching companies:', error);
    }
  };

  const addCompany = async (e) => {
    e.preventDefault();
    try {
      const response = await fetch('http://127.0.0.1:8000/companies/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ name, location }),
      });
      if (response.ok) {
        setName('');
        setLocation('');
        fetchCompanies();
      } else {
        const errorData = await response.json();
        alert(`Error: ${errorData.detail}`);
      }
    } catch (error) {
      console.error('Error adding company:', error);
      alert('An error occurred while adding the company.');
    }
  };

  return (
    <div className="App">
      <h1>Company Manager</h1>
      <form onSubmit={addCompany} className="company-form">
        <input
          type="text"
          placeholder="Company Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
          required
        />
        <input
          type="text"
          placeholder="Location"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
          required
        />
        <button type="submit">Add Company</button>
      </form>
      <h2>Companies</h2>
      {companies.length > 0 ? (
        <table className="company-table">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Location</th>
            </tr>
          </thead>
          <tbody>
            {companies.map((company) => (
              <tr key={company.id}>
                <td>{company.id}</td>
                <td>{company.name}</td>
                <td>{company.location}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p>No companies added yet.</p>
      )}
    </div>
  );
}

export default App;
