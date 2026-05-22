const fs = require('fs');
db = db.getSiblingDB('Fragata_Courses'); // Cambia esto por el nombre de tu base de datos
const collections = ['Courses_available', 'Courses_general'];
const CollectionsEmptyList = ['Messages_rabbitmq'];

collections.forEach((collection) => {
  const filePath = `/docker-entrypoint-initdb.d/${collection}.json`;
  const data = JSON.parse(fs.readFileSync(filePath, 'utf8'));
  // Insertar los datos en la colección
  db[collection].insertMany(data);
});
/* crear colecciones vacias */
CollectionsEmptyList.forEach((collection) => {
  db.createCollection(collection);
});

console.log(
  `
  ------------------- Completado ---------------------
  Se creo DB Fragata_Courses
  Se crearon colecciones ${collections.join(', ')}
  Se crearon colecciones vacias ${CollectionsEmptyList.join(', ')}
  `
);