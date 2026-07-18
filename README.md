* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  background: #f4f7fb;
  font-family: Arial, Helvetica, sans-serif;
}

.container {
  max-width: 1200px;
  margin: auto;
  padding: 50px 20px;
}

.hero {
  text-align: center;
}

.hero h1 {
  font-size: 3rem;
  color: #2563eb;
}

.hero p {
  margin-top: 15px;
  color: #555;
  font-size: 18px;
}

textarea {
  width: 100%;
  height: 170px;
  margin-top: 30px;
  padding: 20px;
  font-size: 16px;
  border-radius: 12px;
  border: 1px solid #ccc;
  resize: none;
}

button {
  margin-top: 25px;
  background: #2563eb;
  color: white;
  padding: 15px 35px;
  border: none;
  border-radius: 10px;
  cursor: pointer;
  font-size: 17px;
}

button:hover {
  background: #1d4ed8;
}

.agents {
  margin-top: 70px;
}

.agents h2 {
  text-align: center;
  margin-bottom: 30px;
}

.grid {
  display: grid;
  grid-template-columns: repeat(2,1fr);
  gap: 20px;
}

.card {
  background: white;
  padding: 25px;
  border-radius: 15px;
  box-shadow: 0 5px 15px rgba(0,0,0,.08);
  font-size: 18px;
  transition: .3s;
}

.card:hover {
  transform: translateY(-5px);
}
