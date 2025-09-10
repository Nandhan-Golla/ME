echo "Staring the servers"

echo "Souring the virtual environment"
source /home/nandhan/work/ME/.venv/bin/activate


cd /home/nandhan/work/ME/gen
uv run server.py &
GEN_PID=$!
echo "Protein Folding service started with PID: $GEN_PID at http://127.0.0.1:5007"

cd ..
echo "Starting IonQ Service"
uv run server.py &
IONQ_PID=$!
echo "IonQ Service started with PID: $IONQ_PID at http://127.0.0.1:5002"

